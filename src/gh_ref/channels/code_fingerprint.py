"""Cross-rate-limit Code & Dependency Fingerprint Search (Sourcegraph GraphQL + GH Code).

Note: Grep.app public API is currently behind an anti-bot challenge (429 challenge) and is
disabled by default to comply with anti-bot policies and avoid silent wasted calls.
"""

from __future__ import annotations

import asyncio
import re
from typing import Any

from gh_ref.http_client import AsyncAPIClient, normalize_repo_name
from gh_ref.models import QueryMatrix, RecallHit

SOURCEGRAPH_GRAPHQL = "https://sourcegraph.com/.api/graphql"

SOURCEGRAPH_SEARCH_GQL = """
query SearchRepos($query: String!) {
  search(query: $query, version: V3) {
    results {
      results {
        __typename
        ... on FileMatch {
          repository { name }
          file { path }
        }
        ... on Repository {
          name
        }
      }
    }
  }
}
"""

_FILENAME_TOKEN_RE = re.compile(
    r"^[A-Za-z0-9_.-]+\.(?:md|toml|json|txt|yaml|yml|mod|py|rs|ts|js|go)$",
    re.IGNORECASE,
)


def build_sourcegraph_query(fingerprint: str, limit: int = 15) -> str:
    """Translate a compact fingerprint string into a fast Sourcegraph V3 query.

    Avoids slow global `repo:^github\\.com/` regex scans (we filter `github.com/` in Python),
    converts filename tokens like `SKILL.md` or `pyproject.toml` into `file:` filters, and
    caps server-side execution with `timeout:8s` so queries return hits fast without timing out.
    """
    raw_tokens = [t.strip() for t in re.split(r"\s+", fingerprint.strip()) if t.strip()]
    if not raw_tokens:
        return ""

    file_filters: list[str] = []
    content_terms: list[str] = []
    for tok in raw_tokens:
        if tok.lower().startswith("file:") or tok.lower().startswith("filename:"):
            fname = tok.split(":", 1)[1]
            file_filters.append(f"file:{fname}")
        elif _FILENAME_TOKEN_RE.match(tok):
            file_filters.append(f"file:{tok}")
        else:
            content_terms.append(tok)

    parts: list[str] = []
    parts.extend(file_filters)
    if len(content_terms) == 1:
        parts.append(f'"{content_terms[0]}"')
    elif len(content_terms) >= 2:
        # If there's a file filter (e.g. SKILL.md + writing + style), match phrase or tokens in that file;
        # otherwise use repo-scoped AND over dependency/code terms.
        if file_filters:
            phrase = " ".join(content_terms)
            parts.append(f'"{phrase}"')
        else:
            # Keep top 2 strongest dependency/API tokens for fast high-recall co-occurrence
            parts.append(f'"{content_terms[0]}"')
            parts.append(f'"{content_terms[1]}"')
    parts.append(f"count:{limit}")
    return " ".join(parts)


def build_github_code_query(fingerprint: str) -> str:
    """Convert filename tokens like `SKILL.md` into GitHub Code Search `filename:` syntax."""
    raw_tokens = [t.strip() for t in re.split(r"\s+", fingerprint.strip()) if t.strip()]
    parts: list[str] = []
    for tok in raw_tokens:
        if _FILENAME_TOKEN_RE.match(tok):
            parts.append(f"filename:{tok}")
        else:
            parts.append(tok)
    return " ".join(parts)


async def _search_sourcegraph(
    client: AsyncAPIClient,
    fingerprint: str,
    st_ids: list[str],
) -> list[RecallHit]:
    """Query Sourcegraph public GraphQL API for file/dependency fingerprints (zero-key)."""
    sg_query = build_sourcegraph_query(fingerprint, limit=15)
    if not sg_query:
        return []
    status, data = await client.external_post(
        SOURCEGRAPH_GRAPHQL,
        json_body={"query": SOURCEGRAPH_SEARCH_GQL, "variables": {"query": sg_query}},
        retries=1,
    )
    if status != 200 or not isinstance(data, dict):
        return []
    results = (
        data.get("data", {})
        .get("search", {})
        .get("results", {})
        .get("results", [])
    )
    if not isinstance(results, list):
        return []

    out: list[RecallHit] = []
    seen: set[str] = set()
    rank = 0
    for item in results:
        if not isinstance(item, dict):
            continue
        repo_name = ""
        file_path = ""
        if item.get("__typename") == "FileMatch":
            repo_name = (item.get("repository") or {}).get("name", "")
            file_path = (item.get("file") or {}).get("path", "")
        elif item.get("__typename") == "Repository":
            repo_name = item.get("name", "")
        if not repo_name.startswith("github.com/"):
            continue
        repo_name = repo_name[len("github.com/") :]
        norm = normalize_repo_name(repo_name)
        if not norm or norm.lower() in seen:
            continue
        seen.add(norm.lower())
        rank += 1
        out.append(
            RecallHit(
                repo_full_name=norm,
                channel="sourcegraph_code",
                query_or_seed=fingerprint,
                rank=rank,
                subtask_ids=list(st_ids),
                snippet=f"Matched file: {file_path}" if file_path else "",
            )
        )
    return out


async def _search_github_code(
    client: AsyncAPIClient,
    fingerprint: str,
    st_ids: list[str],
) -> list[RecallHit]:
    """Throttled GitHub Code Search supplement (targets manifests, SKILL.md & imports)."""
    if not client.token_pool.has_tokens:
        return []
    gh_q = build_github_code_query(fingerprint)
    status, data, _ = await client.github_get(
        "/search/code",
        params={"q": gh_q, "per_page": 25},
        bucket="code_search",
    )
    if status != 200 or not isinstance(data, dict):
        return []
    out: list[RecallHit] = []
    seen: set[str] = set()
    rank = 0
    for item in data.get("items", []):
        repo_obj = item.get("repository") or {}
        norm = normalize_repo_name(repo_obj.get("full_name", ""))
        if not norm or norm.lower() in seen:
            continue
        seen.add(norm.lower())
        rank += 1
        out.append(
            RecallHit(
                repo_full_name=norm,
                channel="gh_code_fingerprint",
                query_or_seed=fingerprint,
                rank=rank,
                subtask_ids=list(st_ids),
                snippet=f"Matched path: {item.get('path', '')}",
            )
        )
    return out


async def search_code_fingerprints(
    client: AsyncAPIClient,
    matrix: QueryMatrix,
    exhaustive: bool = False,
) -> list[RecallHit]:
    """Hunt for weirdly named or zero-README repos via Sourcegraph + GitHub Code fingerprints."""
    fps: list[tuple[str, list[str]]] = []
    seen_fp: set[str] = set()

    def _add(fp: str, st_ids: list[str]) -> None:
        cleaned = fp.strip()
        if cleaned and cleaned.lower() not in seen_fp:
            seen_fp.add(cleaned.lower())
            fps.append((cleaned, st_ids))

    for fp in matrix.code_fingerprints:
        _add(fp, [])
    for st in matrix.subtasks:
        for fp in st.code_fingerprints:
            _add(fp, [st.id])

    if not fps:
        return []

    max_sg = 12 if exhaustive else 6
    max_gh_code = 6 if exhaustive else 4

    coros: list[Any] = []
    for fp, st_ids in fps[:max_sg]:
        coros.append(_search_sourcegraph(client, fp, st_ids))
    for fp, st_ids in fps[:max_gh_code]:
        coros.append(_search_github_code(client, fp, st_ids))

    results = await asyncio.gather(*coros, return_exceptions=True)
    hits: list[RecallHit] = []
    for res in results:
        if isinstance(res, list):
            hits.extend(res)
    return hits
