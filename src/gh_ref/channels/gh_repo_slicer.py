"""GitHub Repository Search with Adaptive Star/Date Slicing + Awesome List Parser."""

from __future__ import annotations

import asyncio
import base64
import re
from typing import Any

from gh_ref.http_client import AsyncAPIClient, extract_github_repos, normalize_repo_name
from gh_ref.models import QueryMatrix, RecallHit

STAR_BUCKETS = [
    "stars:0..15",
    "stars:16..100",
    "stars:101..800",
    "stars:>800",
]


async def _search_repos_once(
    client: AsyncAPIClient,
    query: str,
    per_page: int = 30,
    sort: str | None = None,
) -> tuple[int, list[dict[str, Any]]]:
    params: dict[str, Any] = {"q": query, "per_page": min(per_page, 100)}
    if sort:
        params["sort"] = sort
    status, data, _ = await client.github_get("/search/repositories", params=params, bucket="search")
    if status != 200 or not isinstance(data, dict):
        return 0, []
    return int(data.get("total_count", 0)), list(data.get("items", []))


async def search_github_repos_sliced(
    client: AsyncAPIClient,
    matrix: QueryMatrix,
    exhaustive: bool = False,
) -> list[RecallHit]:
    """Run GitHub Repo Search with automatic star-bucket slicing when total_count is large.

    Prevents GitHub's 1000-result cap and high-star bias from hiding low-star niche gems
    or freshly created modern implementations.
    """
    # Recall-first fairness: round-robin interleave subtask queries FIRST so no subdomain
    # (e.g. microscopic MD/DFT vs macro CFD) is ever starved by query caps.
    tasks_spec: list[tuple[str, str, list[str]]] = []
    subtask_buckets: list[list[tuple[str, str, list[str]]]] = []
    for st in matrix.subtasks:
        bucket: list[tuple[str, str, list[str]]] = []
        for q in st.queries:
            bucket.append(("gh_repo_subtask", q, [st.id]))
        for q in st.cross_domain_queries:
            bucket.append(("gh_repo_cross", q, [st.id]))
        if bucket:
            subtask_buckets.append(bucket)
    max_b = max((len(b) for b in subtask_buckets), default=0)
    for idx in range(max_b):
        for b in subtask_buckets:
            if idx < len(b):
                tasks_spec.append(b[idx])

    for q in matrix.direct_queries:
        tasks_spec.append(("gh_repo_direct", q, []))
    for q in matrix.cross_domain_queries:
        tasks_spec.append(("gh_repo_cross", q, []))

    # Deduplicate exact queries while merging subtask hints
    merged: dict[str, tuple[str, list[str]]] = {}
    for ch, q, st_ids in tasks_spec:
        q_clean = q.strip()
        if not q_clean:
            continue
        if q_clean not in merged:
            merged[q_clean] = (ch, list(st_ids))
        else:
            existing_ch, existing_ids = merged[q_clean]
            for sid in st_ids:
                if sid not in existing_ids:
                    existing_ids.append(sid)
            merged[q_clean] = (existing_ch, existing_ids)

    max_queries = 50 if exhaustive else 28
    query_items = list(merged.items())[:max_queries]
    per_page = 40 if exhaustive else 25
    slice_threshold = 200 if exhaustive else 350

    hits: list[RecallHit] = []

    async def _run_one(q: str, channel: str, st_ids: list[str]) -> list[RecallHit]:
        local_hits: list[RecallHit] = []
        total, items = await _search_repos_once(client, q, per_page=per_page)
        for rank, item in enumerate(items, start=1):
            norm = normalize_repo_name(item.get("full_name", ""))
            if norm:
                local_hits.append(
                    RecallHit(
                        repo_full_name=norm,
                        channel=channel,
                        query_or_seed=q,
                        rank=rank,
                        subtask_ids=list(st_ids),
                        snippet=(item.get("description") or "")[:240],
                    )
                )

        # Adaptive slicing to defeat 1000-cap and surface low-star/recent gems
        if total >= slice_threshold or exhaustive:
            buckets = STAR_BUCKETS if (exhaustive or total >= 800) else ["stars:0..25", "pushed:>2025-01-01"]
            slice_coros = [
                _search_repos_once(client, f"{q} {b}", per_page=20, sort="updated" if "0.." in b else None)
                for b in buckets
            ]
            slice_results = await asyncio.gather(*slice_coros, return_exceptions=True)
            for b, res in zip(buckets, slice_results):
                if isinstance(res, Exception):
                    continue
                _, s_items = res
                for rank, item in enumerate(s_items, start=1):
                    norm = normalize_repo_name(item.get("full_name", ""))
                    if norm:
                        local_hits.append(
                            RecallHit(
                                repo_full_name=norm,
                                channel=f"{channel}_sliced",
                                query_or_seed=f"{q} [{b}]",
                                rank=rank,
                                subtask_ids=list(st_ids),
                                snippet=(item.get("description") or "")[:240],
                            )
                        )
        return local_hits

    batches = await asyncio.gather(
        *[_run_one(q, ch, st_ids) for q, (ch, st_ids) in query_items],
        return_exceptions=True,
    )
    for b in batches:
        if isinstance(b, list):
            hits.extend(b)
    return hits


_MD_LINE_LINK_RE = re.compile(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", re.IGNORECASE)


async def _fetch_readme_text(client: AsyncAPIClient, full_name: str) -> str:
    status, data, _ = await client.github_get(f"/repos/{full_name}/readme", bucket="core")
    if status != 200 or not isinstance(data, dict):
        return ""
    content = data.get("content")
    if not content:
        return ""
    try:
        return base64.b64decode(content).decode("utf-8", errors="ignore")
    except Exception:
        return ""


async def search_awesome_lists(
    client: AsyncAPIClient,
    matrix: QueryMatrix,
    exhaustive: bool = False,
) -> list[RecallHit]:
    """Find curated `awesome-*` / survey repositories and harvest GitHub repo links from their READMEs."""
    raw_queries = list(matrix.awesome_queries)
    if not raw_queries:
        # Synthesize awesome queries from top direct/subtask queries
        for q in (matrix.direct_queries[:2] + [st.name for st in matrix.subtasks[:2]]):
            raw_queries.append(f"awesome {q}")

    max_awesome_queries = 8 if exhaustive else 4
    max_awesome_repos = 10 if exhaustive else 5
    max_links_per_list = 120 if exhaustive else 60

    awesome_repos: list[tuple[str, str]] = []
    seen_awesome: set[str] = set()

    for q in raw_queries[:max_awesome_queries]:
        q_clean = q.strip()
        if not q_clean:
            continue
        if "awesome" not in q_clean.lower() and "curated" not in q_clean.lower():
            q_clean = f"awesome {q_clean}"
        _, items = await _search_repos_once(client, q_clean, per_page=6, sort="stars")
        for item in items:
            norm = normalize_repo_name(item.get("full_name", ""))
            if norm and norm.lower() not in seen_awesome:
                seen_awesome.add(norm.lower())
                awesome_repos.append((norm, q_clean))
                if len(awesome_repos) >= max_awesome_repos:
                    break
        if len(awesome_repos) >= max_awesome_repos:
            break

    hits: list[RecallHit] = []

    async def _parse_one(awesome_repo: str, source_q: str) -> list[RecallHit]:
        readme = await _fetch_readme_text(client, awesome_repo)
        if not readme:
            return []
        local_hits: list[RecallHit] = []
        seen_local: set[str] = {awesome_repo.lower()}
        rank = 0
        for line in readme.splitlines():
            if "github.com/" not in line.lower():
                continue
            repos = extract_github_repos(line)
            for repo in repos:
                if repo.lower() in seen_local:
                    continue
                seen_local.add(repo.lower())
                rank += 1
                local_hits.append(
                    RecallHit(
                        repo_full_name=repo,
                        channel="awesome_list",
                        query_or_seed=f"awesome:{awesome_repo} ({source_q})",
                        rank=rank,
                        snippet=line.strip()[:240],
                    )
                )
                if rank >= max_links_per_list:
                    return local_hits
        return local_hits

    results = await asyncio.gather(
        *[_parse_one(ar, sq) for ar, sq in awesome_repos],
        return_exceptions=True,
    )
    for res in results:
        if isinstance(res, list):
            hits.extend(res)
    return hits
