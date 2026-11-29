"""GitHub authentication token pool and optional external API key discovery."""

from __future__ import annotations

import os
import subprocess
import time
from dataclasses import dataclass, field


@dataclass
class TokenState:
    token: str
    bucket_remaining: dict[str, int] = field(default_factory=dict)
    bucket_reset_at: dict[str, float] = field(default_factory=dict)

    def is_available(self, bucket: str, now: float) -> bool:
        rem = self.bucket_remaining.get(bucket, 999)
        if rem > 1:
            return True
        reset_at = self.bucket_reset_at.get(bucket, 0.0)
        return now >= reset_at

    def wait_seconds(self, bucket: str, now: float) -> float:
        if self.is_available(bucket, now):
            return 0.0
        reset_at = self.bucket_reset_at.get(bucket, now + 5.0)
        return max(0.0, reset_at - now + 0.5)


class TokenPool:
    """Manages one or more GitHub tokens with per-bucket rate-limit tracking.

    Automatically discovers tokens from:
    1. GITHUB_TOKENS (comma-separated)
    2. GITHUB_TOKEN / GH_TOKEN
    3. Local `gh auth token` CLI fallback
    """

    def __init__(self, tokens: list[str] | None = None) -> None:
        raw_tokens: list[str] = []
        if tokens:
            raw_tokens.extend(t.strip() for t in tokens if t and t.strip())
        else:
            env_multi = os.environ.get("GITHUB_TOKENS", "")
            if env_multi:
                raw_tokens.extend(t.strip() for t in env_multi.split(",") if t.strip())
            for env_key in ("GITHUB_TOKEN", "GH_TOKEN"):
                val = os.environ.get(env_key, "").strip()
                if val and val not in raw_tokens:
                    raw_tokens.append(val)
            if not raw_tokens:
                gh_tok = self._read_gh_cli_token()
                if gh_tok:
                    raw_tokens.append(gh_tok)

        seen: set[str] = set()
        self._states: list[TokenState] = []
        for tok in raw_tokens:
            if tok not in seen:
                seen.add(tok)
                self._states.append(TokenState(token=tok))
        self._cursor = 0

    @staticmethod
    def _read_gh_cli_token() -> str | None:
        try:
            proc = subprocess.run(
                ["gh", "auth", "token"],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
            if proc.returncode == 0:
                tok = proc.stdout.strip()
                if tok:
                    return tok
        except (FileNotFoundError, subprocess.SubprocessError, OSError):
            return None
        return None

    @property
    def has_tokens(self) -> bool:
        return len(self._states) > 0

    @property
    def count(self) -> int:
        return len(self._states)

    def acquire(self, bucket: str = "core") -> tuple[str | None, float]:
        """Return (token, wait_seconds_before_use) using round-robin over ready tokens."""
        if not self._states:
            return None, 0.0
        now = time.time()
        n = len(self._states)
        for offset in range(n):
            idx = (self._cursor + offset) % n
            state = self._states[idx]
            if state.is_available(bucket, now):
                self._cursor = (idx + 1) % n
                return state.token, 0.0

        # All tokens currently exhausted for this bucket; pick the earliest reset.
        best_idx = min(range(n), key=lambda i: self._states[i].wait_seconds(bucket, now))
        self._cursor = (best_idx + 1) % n
        best = self._states[best_idx]
        return best.token, best.wait_seconds(bucket, now)

    def update_from_headers(self, token: str | None, bucket: str, headers: dict[str, str]) -> None:
        if not token:
            return
        lower = {k.lower(): v for k, v in headers.items()}
        rem_raw = lower.get("x-ratelimit-remaining")
        reset_raw = lower.get("x-ratelimit-reset")
        retry_after = lower.get("retry-after")
        for state in self._states:
            if state.token == token:
                if rem_raw is not None and rem_raw.isdigit():
                    state.bucket_remaining[bucket] = int(rem_raw)
                if reset_raw is not None:
                    try:
                        state.bucket_reset_at[bucket] = float(reset_raw)
                    except ValueError:
                        pass
                if retry_after is not None:
                    try:
                        state.bucket_remaining[bucket] = 0
                        state.bucket_reset_at[bucket] = time.time() + float(retry_after)
                    except ValueError:
                        pass
                break

    def status_summary(self) -> dict[str, object]:
        return {
            "github_token_count": len(self._states),
            "authenticated": len(self._states) > 0,
            "optional_search_keys": detect_optional_search_keys(),
        }


def detect_optional_search_keys() -> dict[str, bool]:
    """Detect presence of optional commercial web-search API keys without exposing values."""
    return {
        "exa": bool(os.environ.get("EXA_API_KEY", "").strip()),
        "tavily": bool(os.environ.get("TAVILY_API_KEY", "").strip()),
        "serper": bool(os.environ.get("SERPER_API_KEY", "").strip()),
    }
