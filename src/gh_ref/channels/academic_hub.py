"""Academic & Model Hub Channel: ArXiv + Semantic Scholar + HuggingFace (Zero-Key)."""

from __future__ import annotations

import asyncio
import xml.etree.ElementTree as ET
from typing import Any

from gh_ref.http_client import AsyncAPIClient, extract_github_repos
from gh_ref.models import QueryMatrix, RecallHit

ARXIV_API = "https://export.arxiv.org/api/query"
SEMANTIC_SCHOLAR_API = "https://api.semanticscholar.org/graph/v1/paper/search"
HF_SPACES_API = "https://huggingface.co/api/spaces"
HF_PAPERS_API = "https://huggingface.co/api/papers"


async def _search_arxiv(client: AsyncAPIClient, query: str) -> list[RecallHit]:
    """Search ArXiv abstracts & comments for embedded GitHub implementation repos."""
    status, xml_text = await client.external_get(
        ARXIV_API,
        params={
            "search_query": f"all:{query}",
            "start": 0,
            "max_results": 25,
            "sortBy": "relevance",
        },
        headers={"Accept": "application/atom+xml"},
    )
    if status != 200 or not isinstance(xml_text, str):
        return []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return []

    ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
    hits: list[RecallHit] = []
    seen: set[str] = set()
    for rank, entry in enumerate(root.findall("atom:entry", ns), start=1):
        title = (entry.findtext("atom:title", default="", namespaces=ns) or "").strip()
        summary = (entry.findtext("atom:summary", default="", namespaces=ns) or "").strip()
        comment = (entry.findtext("arxiv:comment", default="", namespaces=ns) or "").strip()
        blob = f"{title}\n{comment}\n{summary}"
        for repo in extract_github_repos(blob):
            if repo.lower() not in seen:
                seen.add(repo.lower())
                hits.append(
                    RecallHit(
                        repo_full_name=repo,
                        channel="arxiv_paper",
                        query_or_seed=query,
                        rank=rank,
                        snippet=f"ArXiv: {' '.join(title.split())[:190]}",
                    )
                )
    return hits


async def _search_semantic_scholar(client: AsyncAPIClient, query: str) -> list[RecallHit]:
    """Search Semantic Scholar abstracts for GitHub links (zero-key public endpoint)."""
    status, data = await client.external_get(
        SEMANTIC_SCHOLAR_API,
        params={
            "query": query,
            "limit": 15,
            "fields": "title,abstract,url",
        },
    )
    if status != 200 or not isinstance(data, dict):
        return []
    hits: list[RecallHit] = []
    seen: set[str] = set()
    for rank, paper in enumerate(data.get("data", []), start=1):
        title = paper.get("title") or ""
        abstract = paper.get("abstract") or ""
        for repo in extract_github_repos(f"{title}\n{abstract}"):
            if repo.lower() not in seen:
                seen.add(repo.lower())
                hits.append(
                    RecallHit(
                        repo_full_name=repo,
                        channel="semantic_scholar",
                        query_or_seed=query,
                        rank=rank,
                        snippet=f"Paper: {title[:190]}",
                    )
                )
    return hits


async def _search_huggingface(client: AsyncAPIClient, query: str) -> list[RecallHit]:
    """Search HuggingFace Spaces & Papers metadata for GitHub source links."""
    hits: list[RecallHit] = []
    seen: set[str] = set()

    # 1) HF Spaces (often link directly to GitHub repos in cardData or description)
    status, data = await client.external_get(
        HF_SPACES_API,
        params={"search": query, "limit": 20, "full": "true"},
    )
    if status == 200 and isinstance(data, list):
        for rank, space in enumerate(data, start=1):
            blob = str(space.get("cardData") or "") + "\n" + str(space.get("id") or "")
            for repo in extract_github_repos(blob):
                if repo.lower() not in seen:
                    seen.add(repo.lower())
                    hits.append(
                        RecallHit(
                            repo_full_name=repo,
                            channel="hf_hub",
                            query_or_seed=query,
                            rank=rank,
                            snippet=f"HF Space: {space.get('id', '')}",
                        )
                    )

    # 2) HF Papers search
    p_status, p_data = await client.external_get(
        f"{HF_PAPERS_API}/search",
        params={"q": query},
    )
    if p_status == 200 and isinstance(p_data, list):
        for rank, item in enumerate(p_data[:20], start=1):
            paper = item.get("paper") or item
            title = str(paper.get("title") or "")
            summary = str(paper.get("summary") or "")
            gh_repo = str(paper.get("githubRepo") or "")
            blob = f"{gh_repo}\n{title}\n{summary}"
            for repo in extract_github_repos(blob):
                if repo.lower() not in seen:
                    seen.add(repo.lower())
                    hits.append(
                        RecallHit(
                            repo_full_name=repo,
                            channel="hf_papers",
                            query_or_seed=query,
                            rank=rank,
                            snippet=f"HF Paper: {title[:190]}",
                        )
                    )
    return hits


async def search_academic_hubs(
    client: AsyncAPIClient,
    matrix: QueryMatrix,
    exhaustive: bool = False,
) -> list[RecallHit]:
    """Retrieve code repositories linked from ArXiv, Semantic Scholar, and HuggingFace."""
    if not matrix.enable_academic:
        return []
    queries = list(matrix.academic_queries)
    if not queries:
        queries = (matrix.direct_queries[:2] + matrix.cross_domain_queries[:1])[:3]

    max_q = 6 if exhaustive else 3
    coros: list[Any] = []
    for q in queries[:max_q]:
        qc = q.strip()
        if not qc:
            continue
        coros.append(_search_arxiv(client, qc))
        coros.append(_search_semantic_scholar(client, qc))
        coros.append(_search_huggingface(client, qc))

    results = await asyncio.gather(*coros, return_exceptions=True)
    hits: list[RecallHit] = []
    for res in results:
        if isinstance(res, list):
            hits.extend(res)
    return hits
