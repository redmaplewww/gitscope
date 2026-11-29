"""Community 'Human-Translation' Link Mining: HN Algolia (zero-key) + Optional Exa/Tavily/Serper + Text Ingest."""

from __future__ import annotations

import asyncio
import os
from typing import Any

from gh_ref.http_client import AsyncAPIClient, extract_github_repos
from gh_ref.models import QueryMatrix, RecallHit

HN_ALGOLIA_API = "https://hn.algolia.com/api/v1/search"


async def _search_hn_algolia(client: AsyncAPIClient, query: str) -> list[RecallHit]:
    """Query Hacker News Algolia API for Show HN and discussions linking GitHub repos."""
    hits: list[RecallHit] = []
    seen: set[str] = set()

    # Use concise 3-4 word query for HN Algolia (overly long AND queries return too few hits)
    short_q = " ".join(query.split()[:4])

    # 1) Stories directly linking to github.com (Show HN / Launch posts)
    # 2) Comments recommending github.com repos in discussions
    for tags, q_str in (("story", short_q), ("comment", f"github.com {short_q}")):
        status, data = await client.external_get(
            HN_ALGOLIA_API,
            params={
                "query": q_str,
                "tags": tags,
                "hitsPerPage": 40,
            },
        )
        if status != 200 or not isinstance(data, dict):
            continue
        for rank, item in enumerate(data.get("hits", []), start=1):
            blob = "\n".join(
                str(item.get(k) or "")
                for k in ("url", "title", "story_text", "comment_text", "story_title")
            )
            repos = extract_github_repos(blob)
            title = item.get("title") or item.get("story_title") or ""
            for repo in repos:
                if repo.lower() in seen:
                    continue
                seen.add(repo.lower())
                hits.append(
                    RecallHit(
                        repo_full_name=repo,
                        channel=f"hn_{tags}",
                        query_or_seed=query,
                        rank=rank,
                        snippet=title[:220],
                    )
                )
    return hits


async def _search_exa_optional(client: AsyncAPIClient, query: str) -> list[RecallHit]:
    api_key = os.environ.get("EXA_API_KEY", "").strip()
    if not api_key:
        return []
    status, data = await client.external_post(
        "https://api.exa.ai/search",
        json_body={
            "query": f"{query} open source github repository",
            "numResults": 20,
            "contents": {"text": {"maxCharacters": 1500}},
        },
        headers={"x-api-key": api_key, "Content-Type": "application/json"},
    )
    if status != 200 or not isinstance(data, dict):
        return []
    hits: list[RecallHit] = []
    seen: set[str] = set()
    for rank, res in enumerate(data.get("results", []), start=1):
        blob = f"{res.get('url', '')}\n{res.get('title', '')}\n{res.get('text', '')}"
        for repo in extract_github_repos(blob):
            if repo.lower() not in seen:
                seen.add(repo.lower())
                hits.append(
                    RecallHit(
                        repo_full_name=repo,
                        channel="exa_semantic",
                        query_or_seed=query,
                        rank=rank,
                        snippet=(res.get("title") or "")[:200],
                    )
                )
    return hits


async def _search_tavily_optional(client: AsyncAPIClient, query: str) -> list[RecallHit]:
    api_key = os.environ.get("TAVILY_API_KEY", "").strip()
    if not api_key:
        return []
    status, data = await client.external_post(
        "https://api.tavily.com/search",
        json_body={
            "api_key": api_key,
            "query": f"{query} github.com",
            "max_results": 15,
            "include_raw_content": False,
        },
    )
    if status != 200 or not isinstance(data, dict):
        return []
    hits: list[RecallHit] = []
    seen: set[str] = set()
    for rank, res in enumerate(data.get("results", []), start=1):
        blob = f"{res.get('url', '')}\n{res.get('title', '')}\n{res.get('content', '')}"
        for repo in extract_github_repos(blob):
            if repo.lower() not in seen:
                seen.add(repo.lower())
                hits.append(
                    RecallHit(
                        repo_full_name=repo,
                        channel="tavily_web",
                        query_or_seed=query,
                        rank=rank,
                        snippet=(res.get("title") or "")[:200],
                    )
                )
    return hits


async def _search_serper_optional(client: AsyncAPIClient, query: str) -> list[RecallHit]:
    api_key = os.environ.get("SERPER_API_KEY", "").strip()
    if not api_key:
        return []
    status, data = await client.external_post(
        "https://google.serper.dev/search",
        json_body={"q": f'{query} "github.com/"', "num": 20},
        headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
    )
    if status != 200 or not isinstance(data, dict):
        return []
    hits: list[RecallHit] = []
    seen: set[str] = set()
    for rank, res in enumerate(data.get("organic", []), start=1):
        blob = f"{res.get('link', '')}\n{res.get('title', '')}\n{res.get('snippet', '')}"
        for repo in extract_github_repos(blob):
            if repo.lower() not in seen:
                seen.add(repo.lower())
                hits.append(
                    RecallHit(
                        repo_full_name=repo,
                        channel="serper_web",
                        query_or_seed=query,
                        rank=rank,
                        snippet=(res.get("title") or "")[:200],
                    )
                )
    return hits


async def search_community_links(
    client: AsyncAPIClient,
    matrix: QueryMatrix,
    exhaustive: bool = False,
) -> list[RecallHit]:
    """Mine Hacker News discussions + any configured optional semantic web search providers."""
    queries = list(matrix.community_queries)
    if not queries:
        queries.extend(matrix.direct_queries[:3])
        queries.extend(matrix.cross_domain_queries[:2])
        for st in matrix.subtasks[:3]:
            if st.queries:
                queries.append(st.queries[0])

    # Deduplicate
    unique_q: list[str] = []
    seen_q: set[str] = set()
    for q in queries:
        qc = q.strip()
        if qc and qc.lower() not in seen_q:
            seen_q.add(qc.lower())
            unique_q.append(qc)

    max_q = 10 if exhaustive else 5
    coros: list[Any] = []
    for q in unique_q[:max_q]:
        coros.append(_search_hn_algolia(client, q))
        coros.append(_search_exa_optional(client, q))
        coros.append(_search_tavily_optional(client, q))
        coros.append(_search_serper_optional(client, q))

    results = await asyncio.gather(*coros, return_exceptions=True)
    hits: list[RecallHit] = []
    for res in results:
        if isinstance(res, list):
            hits.extend(res)
    return hits


def ingest_text_as_hits(
    text: str,
    source_label: str = "host_search_web",
    query_label: str = "manual_ingest",
    subtask_ids: list[str] | None = None,
) -> list[RecallHit]:
    """Parse arbitrary web search results / markdown / blog text into RecallHits."""
    repos = extract_github_repos(text)
    st = list(subtask_ids or [])
    return [
        RecallHit(
            repo_full_name=repo,
            channel=source_label,
            query_or_seed=query_label,
            rank=idx,
            subtask_ids=st,
            snippet=f"Ingested from {source_label}",
        )
        for idx, repo in enumerate(repos, start=1)
    ]
