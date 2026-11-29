"""Workspace context scanner (reads docs/manifests for background without locking language)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

DOC_CANDIDATES = [
    "README.md",
    "DESIGN.md",
    "ARCHITECTURE.md",
    "PRD.md",
    "SPEC.md",
    "PLAN.md",
    "docs/README.md",
    "docs/DESIGN.md",
]

MANIFEST_CANDIDATES = [
    "pyproject.toml",
    "requirements.txt",
    "package.json",
    "Cargo.toml",
    "go.mod",
    "pom.xml",
    "Gemfile",
]

IGNORE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".gh-ref",
    "dist",
    "build",
    "target",
}


def parse_manifest_dependencies(filename: str, content: str) -> list[str]:
    """Extract normalized dependency package names from common manifest files."""
    deps: list[str] = []
    lower = filename.lower()

    if lower.endswith("requirements.txt"):
        for line in content.splitlines():
            line = line.split("#", 1)[0].strip()
            if not line or line.startswith("-"):
                continue
            pkg = re.split(r"[<>=!~;\[\s]", line, maxsplit=1)[0].strip()
            if pkg:
                deps.append(pkg)

    elif lower.endswith("pyproject.toml"):
        # Parse PEP 621 dependencies and Poetry dependencies lightly without hard toml assumptions
        in_deps = False
        for line in content.splitlines():
            stripped = line.strip()
            if re.match(r"^dependencies\s*=\s*\[", stripped):
                in_deps = True
                for m in re.findall(r'["\']([A-Za-z0-9_.-]+)', stripped):
                    deps.append(m)
                if "]" in stripped:
                    in_deps = False
                continue
            if in_deps:
                if "]" in stripped:
                    in_deps = False
                for m in re.findall(r'["\']([A-Za-z0-9_.-]+)', stripped):
                    deps.append(m)
        # Also catch [tool.poetry.dependencies]
        poetry_block = re.search(
            r"\[tool\.poetry\.dependencies\](.*?)(?=\n\[|\Z)", content, re.DOTALL
        )
        if poetry_block:
            for line in poetry_block.group(1).splitlines():
                m = re.match(r"^\s*([A-Za-z0-9_.-]+)\s*=", line)
                if m and m.group(1).lower() != "python":
                    deps.append(m.group(1))

    elif lower.endswith("package.json"):
        try:
            data = json.loads(content)
            for key in ("dependencies", "devDependencies", "peerDependencies"):
                block = data.get(key)
                if isinstance(block, dict):
                    deps.extend(str(k) for k in block.keys())
        except ValueError:
            pass

    elif lower.endswith("cargo.toml"):
        for section in re.finditer(
            r"\[(?:dev-)?dependencies\](.*?)(?=\n\[|\Z)", content, re.DOTALL
        ):
            for line in section.group(1).splitlines():
                m = re.match(r"^\s*([A-Za-z0-9_-]+)\s*=", line)
                if m:
                    deps.append(m.group(1))

    elif lower.endswith("go.mod"):
        for line in content.splitlines():
            m = re.match(r"^\s*(?:require\s+)?([a-zA-Z0-9.-]+/[a-zA-Z0-9._/-]+)\s+v[0-9]", line)
            if m:
                deps.append(m.group(1))

    # Deduplicate preserving order
    out: list[str] = []
    seen: set[str] = set()
    for d in deps:
        dl = d.lower()
        if dl not in seen and len(d) > 1:
            seen.add(dl)
            out.append(d)
    return out


def scan_workspace(workspace_dir: Path | str, max_doc_chars: int = 2500) -> dict[str, Any]:
    """Scan local workspace for background docs, manifests, and top-level layout.

    Explicitly marks `language_lock: False` so Host Agent uses existing stack
    for understanding ONLY and never restricts cross-language reference search.
    """
    root = Path(workspace_dir).resolve()
    if not root.exists():
        return {"exists": False, "root": str(root), "language_lock": False}

    top_entries: list[str] = []
    for entry in sorted(root.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
        if entry.name in IGNORE_DIRS:
            continue
        top_entries.append(f"{entry.name}/" if entry.is_dir() else entry.name)
        if len(top_entries) >= 40:
            break

    docs: dict[str, str] = {}
    for rel in DOC_CANDIDATES:
        p = root / rel
        if p.is_file():
            try:
                text = p.read_text(encoding="utf-8", errors="ignore").strip()
                if text:
                    docs[rel] = text[:max_doc_chars]
            except OSError:
                pass

    manifests: dict[str, list[str]] = {}
    for rel in MANIFEST_CANDIDATES:
        p = root / rel
        if p.is_file():
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
                deps = parse_manifest_dependencies(rel, text)
                if deps:
                    manifests[rel] = deps[:50]
            except OSError:
                pass

    return {
        "exists": True,
        "root": str(root),
        "language_lock": False,
        "note": "Workspace context is for understanding problem scope only; do NOT lock target retrieval language.",
        "top_entries": top_entries,
        "docs": docs,
        "manifests": manifests,
    }
