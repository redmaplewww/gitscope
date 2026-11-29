"""Hard Junk Gate & Risk Badge Annotator.

Design red-line (locked in /grill-me):
- HARD DROP ONLY: empty_shell, untouched_template, suspected_malware.
- NEVER DROP for low stars (even 0 stars), archived, old last-push, missing license,
  minimal README, or non-English comments -> KEEP and attach clear risk badges.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone

from gh_ref.models import RepoRecord

CODE_EXTENSIONS = {
    ".py", ".rs", ".go", ".ts", ".tsx", ".js", ".jsx", ".c", ".cc", ".cpp", ".h", ".hpp",
    ".java", ".kt", ".swift", ".rb", ".php", ".cs", ".zig", ".lua", ".sh", ".sql",
    ".scala", ".ex", ".exs", ".clj", ".hs", ".ml", ".jl", ".r", ".m", ".cu", ".wgsl",
    ".vue", ".svelte", ".dart", ".nim", ".v", ".sol",
}

CODE_DIR_HINTS = {
    "src", "lib", "pkg", "cmd", "crates", "app", "apps", "packages", "internal",
    "core", "include", "modules", "engine", "server", "client", "backend", "frontend",
    "scripts", "tools", "plugin", "plugins", "python", "rust", "go", "cpp", "java",
    "skills", "skill", "prompts", "agents", "commands", "rules", "workflows",
}

DOC_ONLY_NAMES = {
    "readme", "readme.md", "readme.rst", "readme.txt", "license", "license.md",
    "license.txt", "copying", ".gitignore", ".gitattributes", "contributing.md",
    "code_of_conduct.md", "security.md", "changelog.md", ".github", "docs", "assets",
    "images", "img", "screenshots", "funding.yml",
}

_MALWARE_PATTERNS = [
    re.compile(r"(?:pass(?:word)?\s*[:=]\s*(?:1234|202[3-9]|changeme|github))", re.IGNORECASE),
    re.compile(r"(?:download\s+(?:the\s+)?(?:loader|activator|crack|keygen|patcher))", re.IGNORECASE),
    re.compile(r"(?:mediafire\.com|mega\.nz|anonfiles|gofile\.io).*(?:\.zip|\.rar|\.exe)", re.IGNORECASE | re.DOTALL),
    re.compile(r"(?:disable\s+(?:windows\s+)?defender|turn\s+off\s+antivirus)", re.IGNORECASE),
]

_TEMPLATE_DESC_RE = re.compile(
    r"^(?:this template should help get you started developing|bootstrapped with create react app|next\.js project bootstrapped)",
    re.IGNORECASE,
)


def is_code_filename(name: str) -> bool:
    lower = name.lower()
    for ext in CODE_EXTENSIONS:
        if lower.endswith(ext):
            return True
    return lower in {"makefile", "dockerfile", "cmakelists.txt"}


def _years_since(iso_str: str | None) -> float | None:
    if not iso_str:
        return None
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        delta = datetime.now(timezone.utc) - dt
        return delta.days / 365.25
    except ValueError:
        return None


def apply_junk_gate_and_badges(record: RepoRecord) -> RepoRecord:
    """Evaluate a RepoRecord for hard-drop junk status and attach non-destructive risk badges."""
    text_blob = f"{record.description}\n{record.readme_excerpt}"

    # 1) Suspected malware / phishing dropper detection (highest priority)
    malware_hits = sum(1 for pat in _MALWARE_PATTERNS if pat.search(text_blob))
    if malware_hits >= 2 or (malware_hits == 1 and record.code_file_count == 0 and record.total_size_kb < 500):
        record.junk_status = "suspected_malware"
        record.junk_reason = "Matched phishing/dropper patterns (suspicious archive/password/AV-disable cues)"
        record.risk_badges = ["[🚨高危疑似投毒]"]
        return record

    # 2) Empty shell detection (ONLY when truly zero code files AND zero code directories)
    root_lower = {e.rstrip("/").lower() for e in record.root_entries}
    has_code_dir = any(d in CODE_DIR_HINTS for d in root_lower)
    has_non_doc_entries = any(e not in DOC_ONLY_NAMES for e in root_lower)
    has_languages = bool(record.languages) or bool(record.primary_lang)

    # Note: Do NOT drop curated awesome lists (they may have 0 code files but are marked separately if needed);
    # actually awesome lists are already parsed into individual repos, so an empty shell is a repo with
    # no languages, no code files, no code dirs, and only README/LICENSE files.
    is_awesome_repo = "awesome" in record.name.lower() or "awesome" in [t.lower() for t in record.topics]

    if (
        not is_awesome_repo
        and record.code_file_count == 0
        and not has_code_dir
        and not has_languages
        and not has_non_doc_entries
        and record.total_size_kb < 200
    ):
        record.junk_status = "empty_shell"
        record.junk_reason = "No source code files, no detected code languages, only boilerplate doc files"
        return record

    # 3) Untouched scaffold template detection (very conservative to avoid killing small PoCs)
    if (
        record.stars <= 2
        and record.code_file_count <= 2
        and record.total_size_kb < 40
        and _TEMPLATE_DESC_RE.search(record.readme_excerpt or record.description or "")
    ):
        record.junk_status = "untouched_template"
        record.junk_reason = "Appears to be an unmodified starter scaffold template"
        return record

    # Passed hard junk gate! Now attach informative risk badges WITHOUT dropping anything.
    record.junk_status = "ok"
    record.junk_reason = ""
    badges: list[str] = []

    if record.stars == 0:
        badges.append("[🌱0星冷门]")
    if record.archived:
        badges.append("[📦已归档完结]")

    age_years = _years_since(record.pushed_at)
    if age_years is not None and age_years >= 2.5:
        badges.append(f"[🕰️停更{age_years:.1f}年·注意依赖老化]")

    if not record.license_spdx or record.license_spdx.upper() in {"NOASSERTION", "NONE", "OTHER"}:
        badges.append("[⚠️无开源协议·仅限借鉴思路]")
    elif "GPL" in record.license_spdx.upper() and "LGPL" not in record.license_spdx.upper():
        badges.append(f"[⚖️{record.license_spdx}强传染协议]")

    if record.readme_length < 250:
        badges.append("[🔇极简/无README·靠源码体检]")

    record.risk_badges = badges
    return record
