"""Snowball Edge 3 & 4: Co-occurring Public GitHub Lists (via Authors/Contributors/Forkers) + Active Forks.

Note: GitHub restricted listing stargazers of third-party repos on REST/GraphQL (404 / empty).
Instead, we harvest public `user.lists` from the highest-signal domain enthusiasts:
seed repo owners, top contributors (`/contributors`), and fork owners (`/forks`), batched
efficiently into aliased GraphQL queries.
"""

from __future__ import annotations

import asyncio
from collections import defaultdict
from typing import Any

from gh_ref.http_client import AsyncAPIClient, normalize_repo_name
from gh_ref.models import RecallHit, RepoRecord

_USER_LISTS_FRAGMENT = """
fragment UserListsFrag on User {
  login
  lists(first: 15) {
    nodes {
      name
      slug
      items(first: 50) {
        nodes {
          ... on Repository {
            nameWithOwner
            description
          }
        }
      }
    }
  }
}
"""


def _build_batch_user_lists_query(logins: list[str]) -> str:
    fields: list[str] = []
    for idx, login in enumerate(logins):
        esc = login.replace('"', '\\"')
        fields.append(f'  u{idx}: user(login: "{esc}") {{ ...UserListsFrag }}')
    return "query BatchUserLists {\n" + "\n".join(fields) + "\n}\n" + _USER_LISTS_FRAGMENT


async def expand_active_forks(
    client: AsyncAPIClient,
    seed: RepoRecord,
    exhaustive: bool = False,
) -> list[RecallHit]:
    """Find active, community-enhanced forks that outpaced or diverged from the seed repo."""
    per_page = 30 if exhaustive else 15
    status, data, _ = await client.github_get(
        f"/repos/{seed.repo_full_name}/forks",
        params={"sort": "stargazers", "per_page": per_page},
        bucket="core",
    )
    if status != 200 or not isinstance(data, list):
        return []

    hits: list[RecallHit] = []
    rank = 0
    for item in data:
        norm = normalize_repo_name(item.get("full_name", ""))
        if not norm or norm.lower() == seed.repo_full_name.lower():
            continue
        fork_stars = int(item.get("stargazers_count") or 0)
        fork_pushed = item.get("pushed_at") or ""
        parent_pushed = seed.pushed_at or ""
        is_newer = bool(fork_pushed and parent_pushed and fork_pushed > parent_pushed)
        if fork_stars >= 2 or is_newer:
            rank += 1
            hits.append(
                RecallHit(
                    repo_full_name=norm,
                    channel="snowball_active_fork",
                    query_or_seed=f"fork_of:{seed.repo_full_name}",
                    rank=rank,
                    snippet=f"Fork (★{fork_stars}, pushed {fork_pushed[:10]}): {(item.get('description') or '')[:160]}",
                )
            )
    return hits


async def _collect_enthusiast_logins(
    client: AsyncAPIClient,
    seeds: list[RepoRecord],
    exhaustive: bool = False,
) -> list[str]:
    """Gather unique GitHub user logins from seed owners, contributors, and fork owners."""
    per_repo = 12 if exhaustive else 6
    max_users = 60 if exhaustive else 30

    logins: list[str] = []
    seen: set[str] = set()

    def _add(login: str | None) -> None:
        if not login:
            return
        low = login.lower()
        if low.endswith("[bot]") or low in {"dependabot", "renovate", "github-actions"}:
            return
        if low not in seen:
            seen.add(low)
            logins.append(login)

    for s in seeds:
        _add(s.owner or s.repo_full_name.split("/", 1)[0])

    async def _fetch_seed_people(seed_name: str) -> list[str]:
        found: list[str] = []
        st_c, contribs, _ = await client.github_get(
            f"/repos/{seed_name}/contributors",
            params={"per_page": per_repo},
            bucket="core",
        )
        if st_c == 200 and isinstance(contribs, list):
            for u in contribs:
                if isinstance(u, dict) and u.get("type") == "User" and u.get("login"):
                    found.append(str(u["login"]))

        st_f, forks, _ = await client.github_get(
            f"/repos/{seed_name}/forks",
            params={"sort": "stargazers", "per_page": per_repo},
            bucket="core",
        )
        if st_f == 200 and isinstance(forks, list):
            for f in forks:
                owner = (f.get("owner") or {}) if isinstance(f, dict) else {}
                if owner.get("type") == "User" and owner.get("login"):
                    found.append(str(owner["login"]))
        return found

    results = await asyncio.gather(
        *[_fetch_seed_people(s.repo_full_name) for s in seeds[: (12 if exhaustive else 8)]],
        return_exceptions=True,
    )
    # Round-robin interleave across seeds so every seed contributes enthusiasts evenly
    buckets = [res for res in results if isinstance(res, list) and res]
    max_len = max((len(b) for b in buckets), default=0)
    for idx in range(max_len):
        for b in buckets:
            if idx < len(b):
                _add(b[idx])
                if len(logins) >= max_users:
                    return logins
    return logins[:max_users]


async def expand_curated_user_lists(
    client: AsyncAPIClient,
    seeds: list[RepoRecord],
    exhaustive: bool = False,
) -> list[RecallHit]:
    """Discover public GitHub User Lists from seed owners, contributors, and forkers.

    Prioritizes lists containing >=2 seed repos (`snowball_co_list`), and also harvests
    lists containing any seed repo (`snowball_user_list`).
    """
    if not client.token_pool.has_tokens or not seeds:
        return []

    seed_lowers = {s.repo_full_name.lower() for s in seeds}
    logins = await _collect_enthusiast_logins(client, seeds, exhaustive=exhaustive)
    if not logins:
        return []

    list_index: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"seed_matches": set(), "repos": [], "label": ""}
    )

    # Batch 10 users per GraphQL query
    batches = [logins[i : i + 10] for i in range(0, len(logins), 10)]
    for batch in batches:
        gql = _build_batch_user_lists_query(batch)
        status, payload = await client.github_graphql(gql)
        if status != 200 or not isinstance(payload, dict):
            continue
        data_map = payload.get("data") or {}
        for idx in range(len(batch)):
            u = data_map.get(f"u{idx}")
            if not isinstance(u, dict):
                continue
            login = u.get("login") or batch[idx]
            lists_nodes = (u.get("lists") or {}).get("nodes") or []
            for lst in lists_nodes:
                if not isinstance(lst, dict):
                    continue
                slug = lst.get("slug") or lst.get("name") or ""
                list_key = f"{login}/{slug}"
                items = (lst.get("items") or {}).get("nodes") or []
                repo_pairs: list[tuple[str, str]] = []
                matched_seeds: set[str] = set()
                for it in items:
                    if not isinstance(it, dict):
                        continue
                    norm = normalize_repo_name(it.get("nameWithOwner", ""))
                    if not norm:
                        continue
                    if norm.lower() in seed_lowers:
                        matched_seeds.add(norm.lower())
                    else:
                        repo_pairs.append((norm, (it.get("description") or "")[:180]))
                if matched_seeds and repo_pairs:
                    entry = list_index[list_key]
                    entry["label"] = f"{login}:{lst.get('name') or slug}"
                    entry["seed_matches"].update(matched_seeds)
                    existing = {r.lower() for r, _ in entry["repos"]}
                    for r, d in repo_pairs:
                        if r.lower() not in existing:
                            existing.add(r.lower())
                            entry["repos"].append((r, d))

    sorted_lists = sorted(
        list_index.values(),
        key=lambda e: (-len(e["seed_matches"]), len(e["repos"])),
    )

    hits: list[RecallHit] = []
    seen_repo: set[str] = set()
    for lst in sorted_lists[: (25 if exhaustive else 12)]:
        co_count = len(lst["seed_matches"])
        ch = "snowball_co_list" if co_count >= 2 else "snowball_user_list"
        base_rank = 1 if co_count >= 2 else 10
        for idx, (repo, desc) in enumerate(lst["repos"][:30], start=0):
            if repo.lower() in seen_repo:
                continue
            seen_repo.add(repo.lower())
            hits.append(
                RecallHit(
                    repo_full_name=repo,
                    channel=ch,
                    query_or_seed=f"list:{lst['label']} (co={co_count})",
                    rank=base_rank + idx,
                    snippet=desc,
                )
            )
    return hits
