"""GitHub Issues & Discussions mining for 'alternative to' / 'inspired by' references.

Hardened against noisy PR/Issue comment pollution:
- Restricts search to `is:issue in:title` so random unrelated mega-repos don't match incidental words.
- Prioritizes external competitor/reference repos linked INSIDE the issue body (not random host repos),
  and emits under a single channel (`gh_issues`) so one issue never double-counts for RRF resonance.
"""

from __future__ import annotations

import asyncio

from gh_ref.http_client import AsyncAPIClient, extract_github_repos, normalize_repo_name
from gh_ref.models import QueryMatrix, RecallHit


async def search_github_issues_alternatives(
    client: AsyncAPIClient,
    matrix: QueryMatrix,
    exhaustive: bool = False,
) -> list[RecallHit]:
    """Mine GitHub Issues whose titles discuss alternatives, comparisons, and inspirations."""
    queries = list(matrix.issue_queries)
    if not queries:
        seeds = matrix.direct_queries[:2] + matrix.cross_domain_queries[:1]
        for s in seeds:
            queries.append(f'{s} ("alternative" OR "similar" OR "inspired")')

    max_q = 6 if exhaustive else 3
    per_page = 20 if exhaustive else 12
    hits: list[RecallHit] = []

    async def _run_one(q: str) -> list[RecallHit]:
        scoped_q = q if "in:title" in q else f"is:issue in:title {q}"
        local: list[RecallHit] = []
        seen_local: set[str] = set()
        status, data, _ = await client.github_get(
            "/search/issues",
            params={"q": scoped_q, "per_page": per_page, "sort": "comments"},
            bucket="search",
        )
        if status != 200 or not isinstance(data, dict):
            return []
        for rank, item in enumerate(data.get("items", []), start=1):
            repo_url = item.get("repository_url", "")
            host_repo = (
                normalize_repo_name(repo_url.split("/repos/", 1)[-1])
                if "/repos/" in repo_url
                else None
            )
            title = (item.get("title") or "")[:200]
            body = f"{title}\n{item.get('body') or ''}"

            # 1) External competitor/reference repos linked inside the issue body (highest signal)
            mentioned = extract_github_repos(body)
            for m_repo in mentioned[:8]:
                if host_repo and m_repo.lower() == host_repo.lower():
                    continue
                if m_repo.lower() not in seen_local:
                    seen_local.add(m_repo.lower())
                    local.append(
                        RecallHit(
                            repo_full_name=m_repo,
                            channel="gh_issues",
                            query_or_seed=q,
                            rank=rank,
                            snippet=f"Mentioned in issue: {title}",
                        )
                    )

            # 2) Include host repo only if it has real community engagement (>=2 comments)
            if host_repo and int(item.get("comments") or 0) >= 2 and host_repo.lower() not in seen_local:
                seen_local.add(host_repo.lower())
                local.append(
                    RecallHit(
                        repo_full_name=host_repo,
                        channel="gh_issues",
                        query_or_seed=q,
                        rank=rank + 5,
                        snippet=f"Issue title: {title}",
                    )
                )
        return local

    batches = await asyncio.gather(
        *[_run_one(q.strip()) for q in queries[:max_q] if q.strip()],
        return_exceptions=True,
    )
    for b in batches:
        if isinstance(b, list):
            hits.extend(b)
    return hits
