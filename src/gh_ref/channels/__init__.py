"""Unified orchestrator across all 7 heterogeneous recall channels."""

from __future__ import annotations

import asyncio
from typing import Any

from gh_ref.channels.academic_hub import search_academic_hubs
from gh_ref.channels.code_fingerprint import search_code_fingerprints
from gh_ref.channels.community_links import search_community_links
from gh_ref.channels.gh_issues import search_github_issues_alternatives
from gh_ref.channels.gh_repo_slicer import search_awesome_lists, search_github_repos_sliced
from gh_ref.channels.pkg_registries import search_package_registries
from gh_ref.http_client import AsyncAPIClient
from gh_ref.models import QueryMatrix, RecallHit


async def run_all_channels(
    client: AsyncAPIClient,
    matrix: QueryMatrix,
    exhaustive: bool = False,
    channels: set[str] | None = None,
) -> tuple[list[RecallHit], dict[str, Any]]:
    """Execute all enabled recall channels concurrently with graceful fault isolation."""
    channel_registry = {
        "gh_repo_slicer": search_github_repos_sliced,
        "awesome_lists": search_awesome_lists,
        "gh_issues": search_github_issues_alternatives,
        "code_fingerprint": search_code_fingerprints,
        "pkg_registries": search_package_registries,
        "community_links": search_community_links,
        "academic_hub": search_academic_hubs,
    }

    selected = [
        (name, fn)
        for name, fn in channel_registry.items()
        if channels is None or name in channels
    ]

    results = await asyncio.gather(
        *[fn(client, matrix, exhaustive=exhaustive) for _, fn in selected],
        return_exceptions=True,
    )

    all_hits: list[RecallHit] = []
    stats: dict[str, Any] = {}
    for (name, _), res in zip(selected, results):
        if isinstance(res, Exception):
            stats[name] = {"status": "error", "error": str(res), "hits": 0, "unique_repos": 0}
        else:
            all_hits.extend(res)
            uniq = {h.repo_full_name.lower() for h in res}
            stats[name] = {"status": "ok", "hits": len(res), "unique_repos": len(uniq)}

    return all_hits, stats
