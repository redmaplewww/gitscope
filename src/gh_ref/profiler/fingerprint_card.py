"""Compact ~100-token Repo Fingerprint Card generator, Orthogonal-Family RRF ranker, and Head/Tail Sharder."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from gh_ref.models import FingerprintCard, RepoRecord

RRF_K = 40.0
MAX_HITS_PER_FAMILY = 2

# Pure boilerplate repo chrome stripped from LLM Fingerprint Cards (raw RepoRecord stays intact).
_BOILERPLATE_TREE_EXACT = {
    ".gitignore",
    ".gitattributes",
    ".gitmodules",
    ".editorconfig",
    ".dockerignore",
    ".npmrc",
    ".nvmrc",
    ".prettierignore",
    ".prettierrc",
    ".prettierrc.json",
    ".prettierrc.yml",
    ".eslintrc",
    ".eslintrc.json",
    ".eslintrc.js",
    ".markdownlint.json",
    ".markdownlint.yml",
    ".markdownlint-cli2.jsonc",
    ".coderabbit.yaml",
    ".pre-commit-config.yaml",
    ".pre-commit-hooks.yaml",
    ".python-version",
    ".lycheeignore",
    ".clawhubignore",
    ".codexignore",
    ".vercelignore",
    ".mailmap",
    ".actrc",
    ".github",
    ".husky",
    ".vscode",
    ".devcontainer",
    ".githooks",
    "license",
    "license.md",
    "license.txt",
    "license-apache",
    "license-mit",
    "readme.md",
    "changelog.md",
    "contributing.md",
    "code_of_conduct.md",
    "security.md",
    "notice",
    "notice.md",
    "attribution.md",
    "third_party_notices.md",
    "governance.md",
    "maintainers.md",
    "contributors.md",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "bun.lock",
    "cargo.lock",
    "uv.lock",
    "poetry.lock",
}


def filter_signal_tree_entries(entries: list[str], limit: int = 8) -> list[str]:
    """Keep functional dirs/files (SKILL.md, src/, scripts/, etc.) and drop boilerplate chrome."""
    kept: list[str] = []
    for entry in entries:
        top = entry.split("/", 1)[0].strip().lower()
        if top in _BOILERPLATE_TREE_EXACT:
            continue
        if top.startswith(("readme.", "changelog.", "license.", ".eslint", ".prettier", ".markdownlint")):
            continue
        kept.append(entry)
        if len(kept) >= limit:
            break
    return kept


def channel_family(channel: str) -> str:
    """Map fine-grained channels into orthogonal discovery families to prevent resonance gaming."""
    ch = channel.lower()
    if ch.startswith("gh_repo"):
        return "gh_repo"
    if ch.startswith("gh_issues"):
        return "gh_issues"
    if ch.startswith("pkg_"):
        return "pkg_registry"
    if ch in {"sourcegraph_code", "gh_code_fingerprint", "grep_app_code"}:
        return "code_fingerprint"
    if ch == "awesome_list":
        return "awesome_list"
    if ch.startswith(("hn_", "host_search_web", "exa_", "tavily_", "serper_")):
        return "community_web"
    if ch in {"arxiv_paper", "semantic_scholar", "hf_hub", "hf_papers"}:
        return "academic"
    if ch.startswith("snowball_"):
        return "snowball"
    return ch


def compute_rrf_score(hits: list[dict[str, Any]]) -> tuple[float, list[str], list[str], list[str]]:
    """Compute Reciprocal Rank Fusion + orthogonal-family cross-channel resonance score.

    Caps within-family RRF contributions (top 2 hits per family) and awards the resonance
    multiplier strictly for DISTINCT orthogonal discovery families, preventing single-channel
    repeated queries or issue double-counting from inflating noise into the Head Pool.
    """
    family_ranks: dict[str, list[int]] = defaultdict(list)
    channels_seen: list[str] = []
    channels_set: set[str] = set()
    provenance: list[str] = []
    subtask_hints: list[str] = []
    subtask_set: set[str] = set()

    for h in hits:
        rank = max(1, int(h.get("rank") or 1))
        ch = str(h.get("channel") or "unknown")
        q = str(h.get("query_or_seed") or "")
        fam = channel_family(ch)
        family_ranks[fam].append(rank)
        if ch not in channels_set:
            channels_set.add(ch)
            channels_seen.append(ch)
        prov_item = f"{ch}:{q[:38]}" if q else ch
        if prov_item not in provenance:
            provenance.append(prov_item)
        for sid in h.get("subtask_ids") or []:
            if sid not in subtask_set:
                subtask_set.add(sid)
                subtask_hints.append(sid)

    rrf = 0.0
    for ranks in family_ranks.values():
        ranks.sort()
        for r in ranks[:MAX_HITS_PER_FAMILY]:
            rrf += 1.0 / (RRF_K + r)

    distinct_families = len(family_ranks)
    resonance_multiplier = 1.0 + 0.35 * max(0, distinct_families - 1)
    subtask_bonus = 1.0 + 0.12 * min(len(subtask_set), 3)
    score = rrf * resonance_multiplier * subtask_bonus
    return score, channels_seen, provenance, subtask_hints


def build_fingerprint_cards(
    hits_grouped: dict[str, list[dict[str, Any]]],
    repos_map: dict[str, RepoRecord],
    already_evaluated: set[str] | None = None,
    include_evaluated: bool = False,
) -> tuple[list[FingerprintCard], list[RepoRecord]]:
    """Build RRF-sorted FingerprintCards for all non-junk candidates.

    Returns (cards, dropped_junk_repos).
    """
    evaluated_set = already_evaluated or set()
    dropped: list[RepoRecord] = []
    scored_items: list[tuple[float, RepoRecord, list[str], list[str], list[str]]] = []

    for repo_lower, hit_list in hits_grouped.items():
        if not include_evaluated and repo_lower in evaluated_set:
            continue
        rec = repos_map.get(repo_lower)
        if rec is None:
            raw_name = hit_list[0]["repo_full_name"]
            rec = RepoRecord(repo_full_name=raw_name, risk_badges=["[ℹ️未拉取元数据]"])

        if rec.junk_status != "ok":
            dropped.append(rec)
            continue

        score, channels, provenance, subtask_hints = compute_rrf_score(hit_list)
        scored_items.append((score, rec, channels, provenance, subtask_hints))

    scored_items.sort(key=lambda item: (-item[0], -item[1].stars, item[1].repo_full_name.lower()))

    cards: list[FingerprintCard] = []
    for idx, (score, rec, channels, provenance, subtask_hints) in enumerate(scored_items, start=1):
        cards.append(
            FingerprintCard(
                card_id=idx,
                repo_full_name=rec.repo_full_name,
                rrf_score=score,
                channel_count=len({channel_family(c) for c in channels}),
                channels=channels,
                provenance=provenance,
                subtask_hints=subtask_hints,
                stars=rec.stars,
                pushed_at=rec.pushed_at,
                license_spdx=rec.license_spdx,
                primary_lang=rec.primary_lang,
                risk_badges=rec.risk_badges,
                description=rec.description,
                topics=rec.topics[:6],
                top_deps=rec.manifest_deps[:7],
                root_entries=filter_signal_tree_entries(rec.root_entries, limit=8),
                code_file_count=rec.code_file_count,
                readme_length=rec.readme_length,
            )
        )
    return cards, dropped


def partition_head_and_tail_shards(
    cards: list[FingerprintCard],
    head_size: int = 60,
    shard_size: int = 65,
    max_shard_bytes: int = 42000,
) -> tuple[list[FingerprintCard], list[list[FingerprintCard]]]:
    """Split cards into Head Pool (Host Main) and byte-safe Tail Shards (<42KB each for single read_file)."""
    head: list[FingerprintCard] = []
    head_bytes = 0
    idx = 0
    while idx < len(cards) and len(head) < head_size:
        card_bytes = len(cards[idx].to_compact_text().encode("utf-8")) + 2
        if head and head_bytes + card_bytes > max_shard_bytes:
            break
        head.append(cards[idx])
        head_bytes += card_bytes
        idx += 1

    shards: list[list[FingerprintCard]] = []
    cur: list[FingerprintCard] = []
    cur_bytes = 0
    for c in cards[idx:]:
        card_bytes = len(c.to_compact_text().encode("utf-8")) + 2
        if cur and (len(cur) >= shard_size or cur_bytes + card_bytes > max_shard_bytes):
            shards.append(cur)
            cur = []
            cur_bytes = 0
        cur.append(c)
        cur_bytes += card_bytes
    if cur:
        shards.append(cur)
    return head, shards
