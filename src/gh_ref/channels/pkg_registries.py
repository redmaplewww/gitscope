"""Package Registry Reverse-Lookup Channel (npm, crates.io, PyPI, pkg.go.dev).

Includes a lexical relevance gate so broad multi-word queries do not pull unrelated
high-popularity packages (e.g. redux-thunk, webpack-bundle-analyzer, s7cmd) into Head Pool.
"""

from __future__ import annotations

import asyncio
import re
from typing import Any

from gh_ref.http_client import AsyncAPIClient, extract_github_repos
from gh_ref.models import QueryMatrix, RecallHit

_GENERIC_PKG_TOKENS = {
    "tool", "tools", "cli", "app", "lib", "library", "auto", "automatic", "open",
    "source", "free", "fast", "local", "ai", "llm", "agent", "skill", "style",
    "analyzer", "generator", "editor", "transfer", "checker", "removal", "trim",
}


def _passes_pkg_relevance(query: str, name: str, description: str, keywords: list[str] | None = None) -> bool:
    """Require at least one meaningful query token (or >=2 tokens if all generic) to match package metadata."""
    q_tokens = [t for t in re.findall(r"[a-zA-Z0-9]{3,}", query.lower())]
    if not q_tokens:
        return True
    blob = f"{name} {description} {' '.join(keywords or [])}".lower()
    specific = [t for t in q_tokens if t not in _GENERIC_PKG_TOKENS]
    if specific:
        return any(t in blob for t in specific)
    matched = sum(1 for t in q_tokens if t in blob)
    return matched >= min(2, len(q_tokens))


async def _search_npm(client: AsyncAPIClient, query: str, st_ids: list[str]) -> list[RecallHit]:
    status, data = await client.external_get(
        "https://registry.npmjs.org/-/v1/search",
        params={"text": query, "size": 20},
    )
    if status != 200 or not isinstance(data, dict):
        return []
    hits: list[RecallHit] = []
    rank = 0
    for obj in data.get("objects", []):
        pkg = obj.get("package") or {}
        name = str(pkg.get("name") or "")
        desc = str(pkg.get("description") or "")
        kws = [str(k) for k in (pkg.get("keywords") or [])]
        if not _passes_pkg_relevance(query, name, desc, kws):
            continue
        links = pkg.get("links") or {}
        blob = " ".join(
            str(links.get(k) or "") for k in ("repository", "homepage", "bugs")
        )
        repos = extract_github_repos(blob)
        if repos:
            rank += 1
            hits.append(
                RecallHit(
                    repo_full_name=repos[0],
                    channel="pkg_npm",
                    query_or_seed=f"npm:{query}",
                    rank=rank,
                    subtask_ids=list(st_ids),
                    snippet=f"npm {name}: {desc[:180]}",
                )
            )
    return hits


async def _search_crates(client: AsyncAPIClient, query: str, st_ids: list[str]) -> list[RecallHit]:
    status, data = await client.external_get(
        "https://crates.io/api/v1/crates",
        params={"q": query, "per_page": 20},
        headers={"User-Agent": "gh-ref/0.1.0 (https://github.com/gh-ref)"},
    )
    if status != 200 or not isinstance(data, dict):
        return []
    hits: list[RecallHit] = []
    rank = 0
    for crate in data.get("crates", []):
        name = str(crate.get("name") or "")
        desc = str(crate.get("description") or "")
        kws = [str(k) for k in (crate.get("keywords") or [])]
        if not _passes_pkg_relevance(query, name, desc, kws):
            continue
        blob = f"{crate.get('repository') or ''} {crate.get('homepage') or ''}"
        repos = extract_github_repos(blob)
        if repos:
            rank += 1
            hits.append(
                RecallHit(
                    repo_full_name=repos[0],
                    channel="pkg_crates",
                    query_or_seed=f"crates:{query}",
                    rank=rank,
                    subtask_ids=list(st_ids),
                    snippet=f"crate {name}: {desc[:180]}",
                )
            )
    return hits


async def _lookup_pypi_package(client: AsyncAPIClient, pkg_name: str, st_ids: list[str]) -> list[RecallHit]:
    """Direct zero-key PyPI JSON lookup for exact/candidate package names."""
    clean = re.sub(r"[^A-Za-z0-9_.-]", "", pkg_name.strip())
    if not clean:
        return []
    status, data = await client.external_get(f"https://pypi.org/pypi/{clean}/json")
    if status != 200 or not isinstance(data, dict):
        return []
    info = data.get("info") or {}
    urls = info.get("project_urls") or {}
    blob = " ".join(
        [str(info.get("home_page") or ""), str(info.get("project_url") or "")]
        + [str(v) for v in urls.values()]
    )
    repos = extract_github_repos(blob)
    if not repos:
        return []
    return [
        RecallHit(
            repo_full_name=repos[0],
            channel="pkg_pypi",
            query_or_seed=f"pypi:{clean}",
            rank=1,
            subtask_ids=list(st_ids),
            snippet=f"pypi {info.get('name', clean)}: {(info.get('summary') or '')[:180]}",
        )
    ]


async def _search_pkg_go_dev(client: AsyncAPIClient, query: str, st_ids: list[str]) -> list[RecallHit]:
    """Extract GitHub-hosted Go modules from pkg.go.dev search HTML (excluding site chrome)."""
    status, html = await client.external_get(
        "https://pkg.go.dev/search",
        params={"q": query, "m": "package"},
        headers={"Accept": "text/html"},
    )
    if status != 200 or not isinstance(html, str):
        return []
    matches = re.findall(r'href="/(github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)', html)
    repos = [
        r
        for r in extract_github_repos("\n".join(matches))
        if r.lower() not in {"golang/go", "golang/pkgsite"}
    ][:20]
    return [
        RecallHit(
            repo_full_name=r,
            channel="pkg_go",
            query_or_seed=f"go:{query}",
            rank=idx,
            subtask_ids=list(st_ids),
            snippet=f"pkg.go.dev match for '{query}'",
        )
        for idx, r in enumerate(repos, start=1)
    ]


async def search_package_registries(
    client: AsyncAPIClient,
    matrix: QueryMatrix,
    exhaustive: bool = False,
) -> list[RecallHit]:
    """Reverse-discover GitHub repos from npm, crates.io, PyPI, and pkg.go.dev."""
    queries: list[tuple[str, list[str]]] = []
    seen: set[str] = set()

    def _add(q: str, st_ids: list[str]) -> None:
        qc = q.strip()
        if qc and qc.lower() not in seen:
            seen.add(qc.lower())
            queries.append((qc, st_ids))

    for q in matrix.package_queries:
        _add(q, [])
    for st in matrix.subtasks:
        for q in st.package_queries:
            _add(q, [st.id])

    if not queries:
        for q in matrix.direct_queries[:3]:
            _add(q, [])

    max_q = 10 if exhaustive else 5
    coros: list[Any] = []
    for q, st_ids in queries[:max_q]:
        coros.append(_search_npm(client, q, st_ids))
        coros.append(_search_crates(client, q, st_ids))
        coros.append(_search_pkg_go_dev(client, q, st_ids))
        if " " not in q and len(q) <= 45:
            coros.append(_lookup_pypi_package(client, q, st_ids))

    pypi_candidates: set[str] = set()
    for fp in matrix.code_fingerprints:
        for tok in fp.split():
            if re.match(r"^[a-zA-Z][a-zA-Z0-9_-]{2,35}$", tok):
                pypi_candidates.add(tok)
    for st in matrix.subtasks:
        for fp in st.code_fingerprints:
            for tok in fp.split():
                if re.match(r"^[a-zA-Z][a-zA-Z0-9_-]{2,35}$", tok):
                    pypi_candidates.add(tok)
    for pkg in list(pypi_candidates)[: (12 if exhaustive else 6)]:
        coros.append(_lookup_pypi_package(client, pkg, []))

    results = await asyncio.gather(*coros, return_exceptions=True)
    hits: list[RecallHit] = []
    for res in results:
        if isinstance(res, list):
            hits.extend(res)
    return hits
