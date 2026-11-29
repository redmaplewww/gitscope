"""Deep Code Inspector: Full Tree, Monorepo Hot-Subdir Locator, and Zero-README Header Sampler."""

from __future__ import annotations

import asyncio
import base64
import re
from collections import defaultdict
from typing import Any

from gh_ref.http_client import AsyncAPIClient
from gh_ref.models import RepoRecord
from gh_ref.profiler.junk_gate import is_code_filename

_IGNORE_TREE_SEGMENTS = {
    "node_modules", "dist", "build", "target", ".git", ".github", "__pycache__",
    "vendor", "third_party", "testdata", "fixtures", "assets", "images", "img",
    "docs", "doc", "examples", "example", "benchmark", "benchmarks",
}

_ENTRYPOINT_HINTS = {
    "main", "index", "app", "core", "engine", "lib", "mod", "cli", "server",
    "client", "pipeline", "scheduler", "worker", "parser", "matcher", "search",
    "runner", "agent", "router", "scanner", "watcher",
}


async def fetch_full_code_tree(
    client: AsyncAPIClient,
    repo: RepoRecord,
    max_paths: int = 350,
) -> list[str]:
    """Fetch recursive file tree via GitHub Git Trees API and filter to meaningful code paths."""
    branch = repo.default_branch or "main"
    status, data, _ = await client.github_get(
        f"/repos/{repo.repo_full_name}/git/trees/{branch}",
        params={"recursive": "1"},
        bucket="core",
    )
    if status != 200 or not isinstance(data, dict):
        return list(repo.root_entries)

    tree = data.get("tree") or []
    code_paths: list[str] = []
    for item in tree:
        if item.get("type") != "blob":
            continue
        path = str(item.get("path") or "")
        if not path:
            continue
        parts = [p.lower() for p in path.split("/")]
        if any(seg in _IGNORE_TREE_SEGMENTS for seg in parts[:-1]):
            continue
        if is_code_filename(parts[-1]) or parts[-1] in {
            "pyproject.toml", "package.json", "cargo.toml", "go.mod", "readme.md",
            "skill.md", "claude.md", "agents.md", "plugin.json",
        } or (
            parts[-1].endswith((".md", ".mdc", ".prompt", ".yaml", ".yml"))
            and any(seg in {"skills", "skill", "prompts", "agents", "commands", "rules", "references"} for seg in parts[:-1])
        ):
            code_paths.append(path)
            if len(code_paths) >= max_paths:
                break
    return code_paths


def locate_hot_subdirectories(
    code_paths: list[str],
    keywords: list[str],
    top_k: int = 6,
) -> list[dict[str, Any]]:
    """Score subdirectories in a repository/monorepo to pinpoint referenceable submodules."""
    kw_tokens = set()
    for kw in keywords:
        for tok in re.findall(r"[a-zA-Z0-9]{2,}", kw.lower()):
            kw_tokens.add(tok)

    dir_files: dict[str, list[str]] = defaultdict(list)
    for p in code_paths:
        parts = p.split("/")
        if len(parts) == 1:
            dir_key = "."
        elif len(parts) == 2:
            dir_key = parts[0]
        else:
            # Group at 2-level or 3-level module granularity (e.g. packages/watcher/src)
            dir_key = "/".join(parts[: min(3, len(parts) - 1)])
        dir_files[dir_key].append(p)

    scored: list[tuple[float, str, list[str], list[str]]] = []
    for d, files in dir_files.items():
        path_blob = (d + " " + " ".join(files[:20])).lower()
        matched_kws = [k for k in kw_tokens if k in path_blob]
        is_test_dir = any(seg in {"test", "tests", "__tests__", "spec"} for seg in d.lower().split("/"))
        score = len(matched_kws) * 3.0 + min(len(files), 25) * 0.15
        if is_test_dir:
            score *= 0.25
        scored.append((score, d, matched_kws, files[:8]))

    scored.sort(key=lambda x: (-x[0], -len(x[3]), x[1]))
    return [
        {
            "dir": d,
            "score": round(sc, 2),
            "matched_keywords": kws,
            "sample_files": sample,
        }
        for sc, d, kws, sample in scored[:top_k]
    ]


def _pick_core_files_for_headers(
    code_paths: list[str],
    hot_dirs: list[dict[str, Any]],
    max_files: int = 4,
) -> list[str]:
    hot_prefixes = [h["dir"] for h in hot_dirs[:3] if h["dir"] != "."]
    scored: list[tuple[float, str]] = []
    for p in code_paths:
        lower = p.lower()
        fname = p.split("/")[-1]
        is_skill_doc = fname.lower() == "skill.md" or (
            fname.lower().endswith((".md", ".mdc", ".prompt"))
            and any(seg in {"skills", "skill", "prompts", "rules"} for seg in lower.split("/")[:-1])
        )
        if not is_code_filename(fname) and not is_skill_doc:
            continue
        if any(seg in {"test", "tests", "__tests__", "spec"} for seg in lower.split("/")):
            continue
        if lower.endswith((".min.js", ".d.ts", "__init__.py")):
            continue
        stem = lower.split("/")[-1].rsplit(".", 1)[0]
        score = 0.0
        if fname.lower() == "skill.md":
            score += 4.0
        if any(p.startswith(pref + "/") for pref in hot_prefixes):
            score += 3.0
        if stem in _ENTRYPOINT_HINTS or any(h in stem for h in _ENTRYPOINT_HINTS):
            score += 2.0
        depth = p.count("/")
        if 1 <= depth <= 3:
            score += 1.0
        scored.append((score, p))

    scored.sort(key=lambda x: (-x[0], len(x[1]), x[1]))
    return [p for _, p in scored[:max_files]]


async def _fetch_file_header(
    client: AsyncAPIClient,
    repo_full_name: str,
    file_path: str,
    max_lines: int = 120,
) -> str:
    status, data, _ = await client.github_get(
        f"/repos/{repo_full_name}/contents/{file_path}", bucket="core"
    )
    if status != 200 or not isinstance(data, dict):
        return ""
    if int(data.get("size") or 0) > 150_000:
        return ""
    content = data.get("content")
    if not content:
        return ""
    try:
        decoded = base64.b64decode(content).decode("utf-8", errors="ignore")
    except Exception:
        return ""
    lines = decoded.splitlines()[:max_lines]
    return "\n".join(lines)


async def deep_inspect_repo(
    client: AsyncAPIClient,
    repo: RepoRecord,
    keywords: list[str] | None = None,
    max_header_files: int = 4,
) -> dict[str, Any]:
    """Pull full recursive code tree, locate hot submodules, and sample core code headers."""
    code_paths = await fetch_full_code_tree(client, repo)
    hot_dirs = locate_hot_subdirectories(code_paths, keywords or [])
    header_targets = _pick_core_files_for_headers(code_paths, hot_dirs, max_files=max_header_files)

    header_texts = await asyncio.gather(
        *[_fetch_file_header(client, repo.repo_full_name, fp) for fp in header_targets],
        return_exceptions=True,
    )
    code_headers: dict[str, str] = {}
    for fp, txt in zip(header_targets, header_texts):
        if isinstance(txt, str) and txt.strip():
            code_headers[fp] = txt

    repo.deep_tree = code_paths
    repo.code_headers = code_headers

    return {
        "repo_full_name": repo.repo_full_name,
        "stars": repo.stars,
        "license_spdx": repo.license_spdx,
        "risk_badges": repo.risk_badges,
        "readme_length": repo.readme_length,
        "code_path_count": len(code_paths),
        "hot_subdirectories": hot_dirs,
        "sampled_code_headers": code_headers,
    }
