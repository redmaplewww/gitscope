"""Fast Blobless Sparse Git Checkout (`git clone --filter=blob:none` + `sparse-checkout`)."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

from gh_ref.http_client import normalize_repo_name


def _validate_sparse_paths(paths: list[str]) -> list[str]:
    clean: list[str] = []
    for p in paths:
        norm = p.strip().replace("\\", "/").strip("/")
        if not norm or norm == ".":
            continue
        if ".." in norm.split("/") or norm.startswith("-"):
            raise ValueError(f"Unsafe sparse checkout path rejected: {p!r}")
        clean.append(norm)
    return clean


def _run_git(args: list[str], cwd: Path | None = None, timeout: int = 120) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def sparse_checkout_repo(
    repo_full_name: str,
    target_paths: list[str],
    dest_root: Path | str = ".gh-ref/repos",
) -> dict[str, Any]:
    """Clone only metadata (`--filter=blob:none --no-checkout`) and materialize selected subdirs/files.

    Even for a multi-GB monorepo, checking out a specific `src/module/` takes ~1-2 seconds and <1 MB.
    """
    norm_repo = normalize_repo_name(repo_full_name)
    if not norm_repo:
        raise ValueError(f"Invalid GitHub repository name: {repo_full_name!r}")

    clean_paths = _validate_sparse_paths(target_paths)
    if not clean_paths:
        raise ValueError("At least one valid target path is required for sparse checkout")

    root = Path(dest_root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    safe_dir = norm_repo.replace("/", "__")
    dest = root / safe_dir
    repo_url = f"https://github.com/{norm_repo}.git"

    if not (dest / ".git").exists():
        clone_proc = _run_git(
            [
                "clone",
                "--filter=blob:none",
                "--no-checkout",
                "--depth",
                "1",
                repo_url,
                str(dest),
            ]
        )
        if clone_proc.returncode != 0:
            return {
                "ok": False,
                "repo_full_name": norm_repo,
                "error": clone_proc.stderr.strip() or clone_proc.stdout.strip(),
            }

    # Use --no-cone if any target looks like an individual file (contains a dot in final segment)
    has_file_target = any("." in p.split("/")[-1] for p in clean_paths)
    init_args = ["sparse-checkout", "init", "--no-cone" if has_file_target else "--cone"]
    _run_git(init_args, cwd=dest)

    set_args = ["sparse-checkout", "set"]
    if has_file_target:
        set_args.append("--no-cone")
    set_args.extend(clean_paths)
    set_proc = _run_git(set_args, cwd=dest)
    if set_proc.returncode != 0:
        return {
            "ok": False,
            "repo_full_name": norm_repo,
            "error": set_proc.stderr.strip() or set_proc.stdout.strip(),
        }

    co_proc = _run_git(["checkout"], cwd=dest)
    if co_proc.returncode != 0:
        return {
            "ok": False,
            "repo_full_name": norm_repo,
            "error": co_proc.stderr.strip() or co_proc.stdout.strip(),
        }

    materialized: list[str] = []
    for f in sorted(dest.rglob("*")):
        if f.is_file() and ".git" not in f.parts:
            materialized.append(str(f.relative_to(dest)).replace("\\", "/"))
            if len(materialized) >= 100:
                break

    return {
        "ok": True,
        "repo_full_name": norm_repo,
        "local_path": str(dest).replace("\\", "/"),
        "requested_paths": clean_paths,
        "materialized_file_count": len(materialized),
        "sample_files": materialized[:25],
    }
