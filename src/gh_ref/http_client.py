"""Async HTTP helpers, GitHub rate-aware client, and GitHub repo URL extraction."""

from __future__ import annotations

import asyncio
import os
import re
from typing import Any

import httpx

from gh_ref.auth import TokenPool

GITHUB_API_BASE = "https://api.github.com"
GITHUB_GRAPHQL_URL = "https://api.github.com/graphql"

# Non-repository GitHub top-level paths that must never be mistaken for owner/repo.
RESERVED_GITHUB_OWNERS = {
    "about",
    "account",
    "apps",
    "blog",
    "codespaces",
    "collections",
    "contact",
    "customer-stories",
    "enterprise",
    "events",
    "explore",
    "features",
    "gist",
    "issues",
    "join",
    "login",
    "logout",
    "marketplace",
    "mobile",
    "new",
    "notifications",
    "organizations",
    "orgs",
    "pricing",
    "pulls",
    "readme",
    "search",
    "security",
    "sessions",
    "settings",
    "showcases",
    "signup",
    "site",
    "solutions",
    "sponsors",
    "stars",
    "team",
    "topics",
    "trending",
    "users",
    "why-github",
}

RESERVED_REPO_NAMES = {
    "followers",
    "following",
    "gists",
    "orgs",
    "packages",
    "projects",
    "repositories",
    "sponsors",
    "stars",
    "tab",
}

_GITHUB_URL_RE = re.compile(
    r"(?:https?://)?(?:www\.)?github\.com/([A-Za-z0-9_.-]{1,39})/([A-Za-z0-9_.-]{1,100})(?=$|[/#?\s)\]>\"'`,;:])",
    re.IGNORECASE,
)

_OWNER_REPO_RE = re.compile(r"^([A-Za-z0-9_.-]{1,39})/([A-Za-z0-9_.-]{1,100})$")


def normalize_repo_name(raw: str) -> str | None:
    """Validate and normalize a GitHub `owner/repo` string."""
    s = raw.strip().strip("/").strip(".,;:!?\"'()[]<>")
    if s.lower().endswith(".git"):
        s = s[:-4]
    m = _OWNER_REPO_RE.match(s)
    if not m:
        return None
    owner, repo = m.group(1), m.group(2)
    if owner.lower() in RESERVED_GITHUB_OWNERS:
        return None
    if repo.lower() in RESERVED_REPO_NAMES:
        return None
    if owner.startswith(".") or repo.startswith(".") or repo in {".", ".."}:
        return None
    return f"{owner}/{repo}"


def extract_github_repos(text: str) -> list[str]:
    """Extract unique normalized `owner/repo` references from arbitrary text/HTML/Markdown."""
    if not text:
        return []
    found: list[str] = []
    seen_lower: set[str] = set()
    for m in _GITHUB_URL_RE.finditer(text):
        norm = normalize_repo_name(f"{m.group(1)}/{m.group(2)}")
        if norm and norm.lower() not in seen_lower:
            seen_lower.add(norm.lower())
            found.append(norm)
    return found


class AsyncAPIClient:
    """Rate-limit-aware async HTTP client shared across channels and profiler."""

    def __init__(
        self,
        token_pool: TokenPool | None = None,
        timeout: float = 25.0,
        max_concurrency: int = 12,
        max_rate_wait: float = 20.0,
    ) -> None:
        self.token_pool = token_pool or TokenPool()
        self.timeout = timeout
        self.max_rate_wait = max_rate_wait
        self._sem = asyncio.Semaphore(max_concurrency)
        headers = {
            "User-Agent": "gh-ref/0.1.0 (high-recall-open-source-reference-finder)",
            "Accept": "application/json",
        }
        try:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(timeout),
                follow_redirects=True,
                headers=headers,
                trust_env=True,
            )
        except httpx.InvalidURL:
            # Windows proxy managers often put unbracketed IPv6 (`::1`) in NO_PROXY,
            # which breaks httpx URLPattern parsing; preserve HTTP/HTTPS proxy explicitly.
            proxy = (
                os.environ.get("HTTPS_PROXY")
                or os.environ.get("https_proxy")
                or os.environ.get("HTTP_PROXY")
                or os.environ.get("http_proxy")
                or os.environ.get("ALL_PROXY")
                or os.environ.get("all_proxy")
            )
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(timeout),
                follow_redirects=True,
                headers=headers,
                proxy=proxy if proxy else None,
                trust_env=False,
            )

    async def __aenter__(self) -> AsyncAPIClient:
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        await self._client.aclose()

    async def github_get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        bucket: str = "core",
        extra_headers: dict[str, str] | None = None,
        retries: int = 3,
    ) -> tuple[int, Any, dict[str, str]]:
        """Execute a GET request to GitHub REST API with token rotation & polite backoff."""
        url = path if path.startswith("http") else f"{GITHUB_API_BASE}{path}"
        for attempt in range(retries):
            token, wait_s = self.token_pool.acquire(bucket)
            if wait_s > 0:
                if wait_s > self.max_rate_wait:
                    return 429, {"message": f"Rate limit wait {wait_s:.1f}s exceeds cap"}, {}
                await asyncio.sleep(wait_s)

            headers = {
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            }
            if token:
                headers["Authorization"] = f"Bearer {token}"
            if extra_headers:
                headers.update(extra_headers)

            async with self._sem:
                try:
                    resp = await self._client.get(url, params=params, headers=headers)
                except httpx.HTTPError as exc:
                    if attempt + 1 >= retries:
                        return 0, {"error": str(exc)}, {}
                    await asyncio.sleep(1.0 * (attempt + 1))
                    continue

            resp_headers = dict(resp.headers)
            self.token_pool.update_from_headers(token, bucket, resp_headers)

            if resp.status_code in (403, 429):
                body_text = resp.text.lower()
                if "rate limit" in body_text or resp.status_code == 429:
                    retry_after = resp_headers.get("retry-after")
                    delay = float(retry_after) if retry_after and retry_after.isdigit() else 2.5 * (attempt + 1)
                    if delay <= self.max_rate_wait and attempt + 1 < retries:
                        await asyncio.sleep(delay)
                        continue
            if resp.status_code in (500, 502, 503, 504) and attempt + 1 < retries:
                await asyncio.sleep(1.5 * (attempt + 1))
                continue

            try:
                data = resp.json()
            except ValueError:
                data = resp.text
            return resp.status_code, data, resp_headers

        return 0, {"error": "Exhausted retries"}, {}

    async def github_graphql(
        self,
        query: str,
        variables: dict[str, Any] | None = None,
        retries: int = 3,
    ) -> tuple[int, dict[str, Any]]:
        """Execute a GitHub GraphQL v4 query."""
        for attempt in range(retries):
            token, wait_s = self.token_pool.acquire("graphql")
            if not token:
                return 401, {"error": "GitHub GraphQL requires an authenticated token"}
            if wait_s > 0:
                if wait_s > self.max_rate_wait:
                    return 429, {"error": f"GraphQL rate limit wait {wait_s:.1f}s exceeds cap"}
                await asyncio.sleep(wait_s)

            headers = {
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
            }
            payload: dict[str, Any] = {"query": query}
            if variables:
                payload["variables"] = variables

            async with self._sem:
                try:
                    resp = await self._client.post(GITHUB_GRAPHQL_URL, json=payload, headers=headers)
                except httpx.HTTPError as exc:
                    if attempt + 1 >= retries:
                        return 0, {"error": str(exc)}
                    await asyncio.sleep(1.0 * (attempt + 1))
                    continue

            self.token_pool.update_from_headers(token, "graphql", dict(resp.headers))
            if resp.status_code in (403, 429, 502, 503, 504) and attempt + 1 < retries:
                await asyncio.sleep(2.0 * (attempt + 1))
                continue
            try:
                data = resp.json()
            except ValueError:
                data = {"error": resp.text}
            return resp.status_code, data
        return 0, {"error": "Exhausted GraphQL retries"}

    async def external_get(
        self,
        url: str,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
        retries: int = 2,
    ) -> tuple[int, Any]:
        """Execute a GET request to an external public API (HN, PyPI, npm, crates, ArXiv, etc.)."""
        for attempt in range(retries):
            async with self._sem:
                try:
                    resp = await self._client.get(url, params=params, headers=headers)
                except httpx.HTTPError as exc:
                    if attempt + 1 >= retries:
                        return 0, {"error": str(exc)}
                    await asyncio.sleep(1.0 * (attempt + 1))
                    continue

            if resp.status_code in (429, 502, 503, 504) and attempt + 1 < retries:
                await asyncio.sleep(1.5 * (attempt + 1))
                continue

            content_type = resp.headers.get("content-type", "").lower()
            if "json" in content_type:
                try:
                    return resp.status_code, resp.json()
                except ValueError:
                    return resp.status_code, resp.text
            return resp.status_code, resp.text
        return 0, {"error": "Exhausted retries"}

    async def external_post(
        self,
        url: str,
        json_body: dict[str, Any],
        headers: dict[str, str] | None = None,
        retries: int = 2,
    ) -> tuple[int, Any]:
        """Execute a POST request to an external API (Sourcegraph, Exa, Tavily, Serper)."""
        for attempt in range(retries):
            async with self._sem:
                try:
                    resp = await self._client.post(url, json=json_body, headers=headers)
                except httpx.HTTPError as exc:
                    if attempt + 1 >= retries:
                        return 0, {"error": str(exc)}
                    await asyncio.sleep(1.0 * (attempt + 1))
                    continue

            if resp.status_code in (429, 502, 503, 504) and attempt + 1 < retries:
                await asyncio.sleep(1.5 * (attempt + 1))
                continue

            try:
                return resp.status_code, resp.json()
            except ValueError:
                return resp.status_code, resp.text
        return 0, {"error": "Exhausted retries"}
