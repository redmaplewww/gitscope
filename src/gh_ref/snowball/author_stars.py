"""Snowball Edge 2: Seed Author Star History Backtracking (Inception Window / Full Scan).

Core insight: Before building a project, an open-source author almost always researched
and starred obscure competitors and reference repos during the creation window.
- If author total stars <= 500 (or --exhaustive): scan all stars (up to cap).
- If author total stars > 500: focus on [created_at - 180d, created_at + 90d] + recent active stars.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from gh_ref.http_client import AsyncAPIClient, normalize_repo_name
from gh_ref.models import RecallHit, RepoRecord

_USER_STARS_GQL = """
query UserStarred($login: String!, $cursor: String) {
  user(login: $login) {
    starredRepositories(first: 100, orderBy: {field: STARRED_AT, direction: DESC}, after: $cursor) {
      totalCount
      pageInfo {
        hasNextPage
        endCursor
      }
      edges {
        starredAt
        node {
          nameWithOwner
          description
        }
      }
    }
  }
}
"""


def _parse_dt(iso: str | None) -> datetime | None:
    if not iso:
        return None
    try:
        return datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return None


async def expand_author_stars(
    client: AsyncAPIClient,
    seed: RepoRecord,
    exhaustive: bool = False,
) -> list[RecallHit]:
    """Mine starred repositories of the seed repo's author using smart creation-window filtering."""
    if not client.token_pool.has_tokens:
        return []
    login = seed.owner or seed.repo_full_name.split("/", 1)[0]
    if not login:
        return []

    created_dt = _parse_dt(seed.created_at)
    pushed_dt = _parse_dt(seed.pushed_at)
    window_start = created_dt - timedelta(days=180) if created_dt else None
    window_end = created_dt + timedelta(days=90) if created_dt else None
    active_start = pushed_dt - timedelta(days=120) if pushed_dt else None

    cursor: str | None = None
    max_pages = 15 if exhaustive else 6
    max_hits = 400 if exhaustive else 120

    hits: list[RecallHit] = []
    seen: set[str] = {seed.repo_full_name.lower()}
    rank = 0

    for page in range(max_pages):
        status, payload = await client.github_graphql(
            _USER_STARS_GQL, variables={"login": login, "cursor": cursor}
        )
        if status != 200 or not isinstance(payload, dict):
            break
        user_obj = (payload.get("data") or {}).get("user")
        if not isinstance(user_obj, dict):
            # Owner is likely an Organization rather than a User
            break
        starred = user_obj.get("starredRepositories") or {}
        total_count = int(starred.get("totalCount") or 0)
        edges = starred.get("edges") or []
        if not edges:
            break

        scan_all = exhaustive or total_count <= 500
        earliest_in_page: datetime | None = None

        for edge in edges:
            starred_at = _parse_dt(edge.get("starredAt"))
            if starred_at is not None:
                earliest_in_page = starred_at
            node = edge.get("node") or {}
            norm = normalize_repo_name(node.get("nameWithOwner", ""))
            if not norm or norm.lower() in seen:
                continue

            in_inception = (
                starred_at is not None
                and window_start is not None
                and window_end is not None
                and window_start <= starred_at <= window_end
            )
            in_active = (
                starred_at is not None
                and active_start is not None
                and starred_at >= active_start
            )

            if scan_all or in_inception or (page == 0 and in_active):
                seen.add(norm.lower())
                rank += 1
                tag = "inception_window" if in_inception else ("full_scan" if scan_all else "recent_active")
                hits.append(
                    RecallHit(
                        repo_full_name=norm,
                        channel="snowball_author_stars",
                        query_or_seed=f"author:{login} ({tag}, seed:{seed.repo_full_name})",
                        rank=rank if not in_inception else max(1, rank // 2),
                        snippet=(node.get("description") or "")[:200],
                    )
                )
                if len(hits) >= max_hits:
                    return hits

        page_info = starred.get("pageInfo") or {}
        if not page_info.get("hasNextPage"):
            break
        cursor = page_info.get("endCursor")
        if not cursor:
            break

        # Early stop once we've walked past the seed's inception window (for heavy stargazers)
        if not scan_all and window_start is not None and earliest_in_page is not None:
            if earliest_in_page < window_start:
                break

    return hits
