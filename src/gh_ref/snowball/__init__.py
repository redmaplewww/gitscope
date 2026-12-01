"""Unified Snowball Expansion Orchestrator."""

from __future__ import annotations

import asyncio
from typing import Any

from gh_ref.db import StateStore
from gh_ref.http_client import AsyncAPIClient
from gh_ref.models import RecallHit, RepoRecord
from gh_ref.snowball.author_stars import expand_author_stars
from gh_ref.snowball.curated_lists import expand_active_forks, expand_curated_user_lists
from gh_ref.snowball.readme_links import expand_seed_readme


async def run_snowball_expansion(
    client: AsyncAPIClient,
    store: StateStore,
    session_id: str,
    seeds: list[RepoRecord],
    exhaustive: bool = False,
) -> tuple[list[RecallHit], dict[str, Any]]:
    """Run all 4 snowball graph edges across unexpanded seeds with cursor deduplication."""
    expanded = await store.get_expanded_cursors(session_id)
    max_seeds = 20 if exhaustive else 12
    # Skip seeds whose all 4 graph edges are already expanded so Round 2/3/4 keep discovering new frontiers
    unexpanded_seeds = [
        s
        for s in seeds
        if any(
            (s.repo_full_name.lower(), edge) not in expanded
            for edge in ("readme_links", "author_stars", "active_forks", "user_lists")
        )
    ]
    active_seeds = unexpanded_seeds[:max_seeds]

    coros: list[Any] = []
    meta: list[tuple[str, str]] = []  # (seed_name, edge_type)

    for seed in active_seeds:
        sl = seed.repo_full_name.lower()
        if (sl, "readme_links") not in expanded:
            coros.append(expand_seed_readme(client, seed.repo_full_name))
            meta.append((seed.repo_full_name, "readme_links"))
        if (sl, "author_stars") not in expanded:
            coros.append(expand_author_stars(client, seed, exhaustive=exhaustive))
            meta.append((seed.repo_full_name, "author_stars"))
        if (sl, "active_forks") not in expanded:
            coros.append(expand_active_forks(client, seed, exhaustive=exhaustive))
            meta.append((seed.repo_full_name, "active_forks"))

    # Co-occurring public user lists operate across the full seed cohort jointly
    list_seeds = [s for s in active_seeds if (s.repo_full_name.lower(), "user_lists") not in expanded]
    if list_seeds:
        coros.append(expand_curated_user_lists(client, list_seeds, exhaustive=exhaustive))
        meta.append(("__cohort__", "user_lists"))

    results = await asyncio.gather(*coros, return_exceptions=True)

    hits: list[RecallHit] = []
    edge_stats: dict[str, int] = {
        "readme_links": 0,
        "author_stars": 0,
        "active_forks": 0,
        "user_lists": 0,
    }
    for (seed_name, edge_type), res in zip(meta, results):
        if isinstance(res, list):
            hits.extend(res)
            edge_stats[edge_type] = edge_stats.get(edge_type, 0) + len(res)
            if seed_name == "__cohort__":
                for s in list_seeds:
                    await store.mark_cursor_expanded(session_id, s.repo_full_name, "user_lists")
            else:
                await store.mark_cursor_expanded(session_id, seed_name, edge_type)

    return hits, {
        "seeds_processed": [s.repo_full_name for s in active_seeds],
        "edge_hits": edge_stats,
        "total_hits": len(hits),
    }
