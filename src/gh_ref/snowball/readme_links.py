"""Snowball Edge 1: Harvest Related / Credits / Comparison / Alternative links from seed READMEs."""

from __future__ import annotations

import base64
import re

from gh_ref.http_client import AsyncAPIClient, extract_github_repos
from gh_ref.models import RecallHit

_HIGH_SIGNAL_HEADING_RE = re.compile(
    r"^#{1,4}\s+.*(?:related|similar|alternative|comparison|compare|inspired|credit|acknowledge|prior\s+art|reference|see\s+also|benchmark|ecosystem|built\s+with)",
    re.IGNORECASE,
)


async def _fetch_full_readme(client: AsyncAPIClient, full_name: str) -> str:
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


def parse_readme_snowball_links(seed_repo: str, readme_text: str) -> list[RecallHit]:
    """Extract GitHub repos linked inside a seed README, prioritizing Related/Credits sections."""
    if not readme_text:
        return []
    in_high_signal = False
    priority_repos: list[tuple[str, str]] = []
    other_repos: list[tuple[str, str]] = []
    seen: set[str] = {seed_repo.lower()}

    for line in readme_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            in_high_signal = bool(_HIGH_SIGNAL_HEADING_RE.match(stripped))
            continue
        if "github.com/" not in stripped.lower():
            continue
        for repo in extract_github_repos(stripped):
            rl = repo.lower()
            if rl in seen:
                continue
            # Ignore same-owner badge/workflow links unless distinct repo
            seen.add(rl)
            if in_high_signal:
                priority_repos.append((repo, stripped[:200]))
            else:
                other_repos.append((repo, stripped[:200]))

    hits: list[RecallHit] = []
    for idx, (repo, snip) in enumerate(priority_repos[:50], start=1):
        hits.append(
            RecallHit(
                repo_full_name=repo,
                channel="snowball_readme_related",
                query_or_seed=f"readme_related:{seed_repo}",
                rank=idx,
                snippet=snip,
            )
        )
    for idx, (repo, snip) in enumerate(other_repos[:30], start=1):
        hits.append(
            RecallHit(
                repo_full_name=repo,
                channel="snowball_readme_link",
                query_or_seed=f"readme_link:{seed_repo}",
                rank=idx + 15,
                snippet=snip,
            )
        )
    return hits


async def expand_seed_readme(client: AsyncAPIClient, seed_repo: str) -> list[RecallHit]:
    readme = await _fetch_full_readme(client, seed_repo)
    return parse_readme_snowball_links(seed_repo, readme)
