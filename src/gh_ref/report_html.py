"""Self-contained, offline editorial HTML report renderer for gh-ref.

Design philosophy (Anti-AI-Slop):
- Warm paper editorial palette (#FAF9F6 bg, #18181B ink, 1px #E2DFD7 rules, single navy accent #1D3557).
- Zero external CDN dependencies, zero emojis, zero gradients, zero decorative charts.
- Page 1 ("精选推荐") strictly spotlights 5-10 goal-aligned repositories with honest fit/takeaway/caveat notes.
- All remaining repositories (100% zero-blind-drop) live cleanly in hash-routed sub-pages:
  #/picks (5-10 spotlight), #/subtasks (subtask matrix), #/all (full filterable ledger + checkout dock), #/audit.
"""

from __future__ import annotations

import html
import json
import math
from collections import Counter
from datetime import datetime
from typing import Any

from gh_ref.db import CORE_VERDICTS, VALUABLE_VERDICTS
from gh_ref.models import (
    ConvergenceMetrics,
    CuratedPick,
    CuratedPicksDoc,
    EvaluationRecord,
    PickLens,
    QueryMatrix,
    RepoRecord,
)
from gh_ref.profiler.fingerprint_card import compute_rrf_score, filter_signal_tree_entries
from gh_ref.report_html_template import HTML_TEMPLATE


def _safe_json_for_script(obj: Any) -> str:
    """Serialize JSON safely for inline <script type='application/json'> embedding."""
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return (
        raw.replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def _compact_risk_tags(rec: RepoRecord) -> list[str]:
    """Convert raw risk_badges into restrained, emoji-free monospace tags."""
    tags: list[str] = []
    if rec.stars == 0:
        tags.append("0星")
    if rec.readme_length < 200:
        tags.append("极简/无README")
    if not rec.license_spdx or rec.license_spdx.upper() in {"NOASSERTION", "NOLOCENSE", "NONE"}:
        tags.append("无开源协议")
    elif any(g in rec.license_spdx.upper() for g in ("AGPL", "GPL-3", "GPL-2")):
        tags.append(rec.license_spdx)
    if rec.archived:
        tags.append("已归档")
    # Check stale badge text if present
    for b in rec.risk_badges:
        if "停更" in b:
            cleaned = b.strip("[]").replace("🕰️", "").strip()
            tags.append(cleaned)
            break
    return tags


def _default_takeaway_paths(rec: RepoRecord, ev: EvaluationRecord) -> list[str]:
    if ev.target_paths:
        return list(ev.target_paths[:5])
    if rec.code_headers:
        return list(rec.code_headers.keys())[:4]
    return filter_signal_tree_entries(rec.root_entries, limit=4)


def _auto_curate_picks(
    goal: str,
    matrix: QueryMatrix | None,
    repos_map: dict[str, RepoRecord],
    hits_grouped: dict[str, list[dict[str, Any]]],
    core_evals: list[EvaluationRecord],
    target_count: int = 8,
) -> CuratedPicksDoc:
    """Fallback diversified curator when no explicit curated_picks.json is supplied."""
    scored: list[tuple[float, EvaluationRecord, RepoRecord]] = []
    for ev in core_evals:
        rl = ev.repo_full_name.lower()
        rec = repos_map.get(rl) or RepoRecord(repo_full_name=ev.repo_full_name)
        hits = hits_grouped.get(rl, [])
        rrf = compute_rrf_score(hits)[0] if hits else 0.0
        role_w = {"direct_peer": 1.25, "submodule_ref": 1.1, "cross_domain_ref": 1.0, "library_block": 0.95}.get(
            ev.verdict, 0.8
        )
        seed_w = 1.2 if ev.is_seed else 1.0
        scored.append((rrf * role_w * seed_w + min(rec.stars, 5000) / 50000.0, ev, rec))

    scored.sort(key=lambda x: (-x[0], -x[2].stars, x[1].repo_full_name.lower()))

    chosen: list[tuple[EvaluationRecord, RepoRecord]] = []
    chosen_lowers: set[str] = set()
    subtask_covered: set[str] = set()

    # Pass 1: Cover each subtask with its strongest non-duplicate representative
    subtask_ids = [st.id for st in (matrix.subtasks if matrix else [])]
    for st_id in subtask_ids:
        for _, ev, rec in scored:
            rl = ev.repo_full_name.lower()
            if rl in chosen_lowers:
                continue
            if st_id in ev.mapped_subtasks:
                chosen.append((ev, rec))
                chosen_lowers.add(rl)
                subtask_covered.add(st_id)
                break

    # Pass 2: Fill remaining slots up to target_count (keeping role diversity)
    for _, ev, rec in scored:
        if len(chosen) >= target_count:
            break
        rl = ev.repo_full_name.lower()
        if rl in chosen_lowers:
            continue
        chosen.append((ev, rec))
        chosen_lowers.add(rl)

    role_labels = {
        "direct_peer": "直接对标",
        "submodule_ref": "核心模块",
        "cross_domain_ref": "跨界同构",
        "library_block": "底层积木",
    }
    picks: list[CuratedPick] = []
    for ev, rec in chosen[:10]:
        st_prefix = f"{'/'.join(ev.mapped_subtasks[:2])} · " if ev.mapped_subtasks else ""
        slot = f"{st_prefix}{role_labels.get(ev.verdict, '推荐参考')}"
        caveats: list[str] = []
        if not rec.license_spdx or rec.license_spdx.upper() in {"NOASSERTION", "NONE"}:
            caveats.append("未声明明确开源协议，仅建议借鉴架构与思路")
        elif any(g in rec.license_spdx.upper() for g in ("AGPL", "GPL")):
            caveats.append(f"采用 {rec.license_spdx} 传染性协议，商用集成前请核查边界")
        if rec.readme_length < 200:
            caveats.append("README 极简或缺失，需直接阅读仓库源码/配置文件")
        if rec.archived:
            caveats.append("仓库已归档停止维护，注意依赖版本老化")
        caveat_txt = "；".join(caveats) if caveats else "建议结合自身语言栈与目录结构做局部抽离复用。"
        picks.append(
            CuratedPick(
                repo_full_name=rec.repo_full_name,
                slot_label=slot,
                fit_reason=ev.reference_note or rec.description or "多通道命中，与本次检索目标高度契合。",
                takeaway_paths=_default_takeaway_paths(rec, ev),
                caveat=caveat_txt,
            )
        )

    return CuratedPicksDoc(
        title=goal,
        strategy_note=(
            f"以下 {len(picks)} 个仓库按本次检索目标与子任务覆盖度从全量合格池中自动精选，"
            f"优先兼顾直接对标、可复用模块与跨界思路；完整分类矩阵与全量候选台账请切换上方子页面查看。"
        ),
        picks=picks,
    )


_ROLE_LABELS_ZH = {
    "direct_peer": "直接对标",
    "submodule_ref": "局部模块",
    "cross_domain_ref": "跨界同构",
    "library_block": "底层积木",
    "qualified_backup": "长尾备查",
}


def _parse_ym_months(ym: str) -> int | None:
    if not ym or len(ym) < 7 or "-" not in ym:
        return None
    try:
        y_s, m_s = ym[:7].split("-", 1)
        return int(y_s) * 12 + int(m_s)
    except ValueError:
        return None


def _default_caveat_from_item(item: dict[str, Any]) -> str:
    caveats: list[str] = []
    lic = str(item.get("license") or "")
    if not item.get("has_license"):
        caveats.append("未声明明确开源协议，仅建议借鉴架构与思路")
    elif any(g in lic.upper() for g in ("AGPL", "GPL")):
        caveats.append(f"采用 {lic} 传染性协议，商用集成前请核查边界")
    if int(item.get("readme_len", 0)) < 200:
        caveats.append("README 极简或缺失，需直接阅读源码与配置")
    if "已归档" in (item.get("risk_tags") or []):
        caveats.append("仓库已归档停止维护，注意依赖老化")
    return "；".join(caveats) if caveats else "建议结合自身技术栈评估依赖与边界后按需复用。"


def _select_diverse(
    scored: list[tuple[float, dict[str, Any]]],
    target_count: int = 8,
    max_per_bucket: int = 2,
) -> list[dict[str, Any]]:
    """Select top-N items while capping any single LLM category/subtask to prevent domination."""
    chosen: list[dict[str, Any]] = []
    chosen_keys: set[str] = set()
    bucket_counts: Counter[str] = Counter()

    def _bucket(item: dict[str, Any]) -> str:
        if item.get("category"):
            return str(item["category"])
        subs = item.get("subtasks") or []
        if subs:
            return str(subs[0])
        return str(item.get("verdict") or "other")

    for _, item in scored:
        if len(chosen) >= target_count:
            break
        rl = item["repo"].lower()
        if rl in chosen_keys:
            continue
        b = _bucket(item)
        if bucket_counts[b] >= max_per_bucket:
            continue
        chosen.append(item)
        chosen_keys.add(rl)
        bucket_counts[b] += 1

    # Fallback pass if diversity cap left slots unfilled (e.g., narrow single-category query)
    for _, item in scored:
        if len(chosen) >= target_count:
            break
        rl = item["repo"].lower()
        if rl in chosen_keys:
            continue
        chosen.append(item)
        chosen_keys.add(rl)

    return chosen


def _enrich_pick_dict(
    idx: int,
    base: dict[str, Any],
    *,
    slot_label: str,
    fit_reason: str,
    takeaway_paths: list[str],
    caveat: str,
    rank_signal: str = "",
) -> dict[str, Any]:
    return {
        "index": idx,
        "repo": base["repo"],
        "url": base["url"],
        "slot_label": slot_label or "推荐参考",
        "fit_reason": fit_reason or base.get("note") or base.get("desc") or "与本次检索目标高度相关。",
        "takeaway_paths": takeaway_paths or base.get("paths") or [],
        "caveat": caveat or _default_caveat_from_item(base),
        "rank_signal": rank_signal,
        "category": base.get("category", ""),
        "stars": base["stars"],
        "lang": base["lang"],
        "license": base["license"],
        "pushed": base["pushed"],
        "risk_tags": base["risk_tags"],
        "channels": base["channels"],
        "verdict": base["verdict"],
        "subtasks": base["subtasks"],
        "matched_lenses": [],
    }


def _build_multi_lens_picks(
    curated_doc: CuratedPicksDoc,
    has_explicit_curator: bool,
    repos_out: list[dict[str, Any]],
    repos_index: dict[str, dict[str, Any]],
    repos_map: dict[str, RepoRecord],
    hits_grouped: dict[str, list[dict[str, Any]]],
    primary_picks_out: list[dict[str, Any]],
    target_count: int = 8,
) -> list[dict[str, Any]]:
    """Build multi-dimensional recommendation lenses (LLM Goal + 4 orthogonal deterministic algorithms + optional custom lenses)."""
    curated_prose_by_repo: dict[str, dict[str, Any]] = {
        p["repo"].lower(): p for p in primary_picks_out
    }

    # Reference month anchor = max pushed month across corpus (immune to host clock drift / snapshots)
    parsed_months = [m for r in repos_out if (m := _parse_ym_months(r.get("pushed", ""))) is not None]
    ref_month = max(parsed_months) if parsed_months else (datetime.now().year * 12 + datetime.now().month)

    def _months_ago(item: dict[str, Any]) -> int:
        m = _parse_ym_months(item.get("pushed", ""))
        if m is None:
            return 36
        return max(0, ref_month - m)

    def _is_archived(item: dict[str, Any]) -> bool:
        return "已归档" in (item.get("risk_tags") or [])

    def _lic_weight(item: dict[str, Any]) -> float:
        if not item.get("has_license"):
            return 0.55
        lic = str(item.get("license") or "").upper()
        if any(p in lic for p in ("MIT", "APACHE", "BSD", "ISC", "MPL", "UNLICENSE")):
            return 1.18
        if any(g in lic for g in ("AGPL", "GPL")):
            return 0.88
        return 1.0

    def _materialize_lens_picks(
        selected_items: list[dict[str, Any]],
        slot_fn: Any,
        signal_fn: Any,
    ) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for idx, item in enumerate(selected_items[:10], start=1):
            rl = item["repo"].lower()
            cur = curated_prose_by_repo.get(rl)
            out.append(
                _enrich_pick_dict(
                    idx,
                    item,
                    slot_label=slot_fn(item),
                    fit_reason=(cur["fit_reason"] if cur else "") or item.get("note") or item.get("desc") or "",
                    takeaway_paths=(cur["takeaway_paths"] if cur else []) or item.get("paths") or [],
                    caveat=(cur["caveat"] if cur else "") or _default_caveat_from_item(item),
                    rank_signal=signal_fn(item),
                )
            )
        return out

    lenses: list[dict[str, Any]] = []

    # Lens 1: Goal-Aligned Primary Picks (LLM Curator or Auto-Curated)
    for p in primary_picks_out:
        if not p.get("rank_signal"):
            st_str = "/".join(p.get("subtasks", [])[:2])
            p["rank_signal"] = (f"{st_str} · " if st_str else "") + _ROLE_LABELS_ZH.get(p.get("verdict", ""), "核心推荐")
    lenses.append(
        {
            "id": "goal",
            "label": "目标综合",
            "algorithm_tag": "LLM 目标分层策展" if has_explicit_curator else "自动目标均衡精选",
            "rationale": "结合本次检索目标与全局分层，跨主要赛道均衡挑选首选样本，先看懂完整版图。",
            "picks": primary_picks_out,
        }
    )

    core_pool = [r for r in repos_out if r.get("is_core")]
    base_pool = core_pool if len(core_pool) >= 4 else repos_out

    # Lens 2: Production & Reproducible (成熟可落地)
    prod_candidates = [
        r
        for r in base_pool
        if r.get("has_license")
        and not _is_archived(r)
        and int(r.get("readme_len", 0)) >= 400
        and int(r.get("stars", 0)) >= 15
    ]
    if len(prod_candidates) < 4:
        prod_candidates = [r for r in base_pool if r.get("has_license") and not _is_archived(r)] or base_pool

    prod_scored: list[tuple[float, dict[str, Any]]] = []
    for r in prod_candidates:
        ma = _months_ago(r)
        rec_w = 1.25 if ma <= 6 else (1.15 if ma <= 12 else (1.0 if ma <= 24 else 0.78))
        role_w = 1.15 if r["verdict"] in ("direct_peer", "library_block") else 1.0
        sc = (
            math.log10(max(0, int(r["stars"])) + 10)
            * _lic_weight(r)
            * rec_w
            * role_w
            * (1.0 + 1.8 * float(r.get("rrf", 0.0)))
        )
        prod_scored.append((sc, r))
    prod_scored.sort(key=lambda x: (-x[0], -x[1]["stars"], x[1]["repo"].lower()))
    prod_selected = _select_diverse(prod_scored, target_count=target_count, max_per_bucket=2)
    if prod_selected:
        lenses.append(
            {
                "id": "production",
                "label": "成熟可落地",
                "algorithm_tag": "明确协议 · 非归档 · 完整文档 · 星标与活跃度加权 · 跨类限额",
                "rationale": "优先筛选协议清晰、文档完整、仍在维护的成熟项目，限制单一分类席位防垄断，适合直接复现或工程集成。",
                "picks": _materialize_lens_picks(
                    prod_selected,
                    slot_fn=lambda r: f"{r['category'] or _ROLE_LABELS_ZH.get(r['verdict'], '成熟参考')} · 成熟可落地",
                    signal_fn=lambda r: f"{r['license']} · ★{r['stars']:,} · 更新 {r['pushed'] or '未知'}",
                ),
            }
        )

    # Lens 3: Hidden Gems / Anti-Star-Bias (冷门黑马)
    gem_candidates = [
        r for r in base_pool if int(r.get("stars", 0)) < 150 and not _is_archived(r)
    ]
    if len(gem_candidates) < 4:
        gem_candidates = [r for r in base_pool if int(r.get("stars", 0)) < 350 and not _is_archived(r)]
    if len(gem_candidates) < 3 and len(base_pool) >= 3:
        by_star = sorted(base_pool, key=lambda r: int(r.get("stars", 0)))
        gem_candidates = by_star[: max(4, len(by_star) // 2)]

    gem_scored: list[tuple[float, dict[str, Any]]] = []
    for r in gem_candidates:
        ma = _months_ago(r)
        rec_w = 1.25 if ma <= 12 else (1.05 if ma <= 24 else 0.85)
        snow_w = 1.38 if r.get("from_snowball") else 1.0
        ch_w = 1.0 + 0.28 * min(len(r.get("channels") or []), 4)
        role_w = {
            "direct_peer": 1.35,
            "submodule_ref": 1.25,
            "cross_domain_ref": 1.15,
            "library_block": 0.95,
        }.get(r["verdict"], 0.8)
        low_star_boost = 1.15 if int(r["stars"]) < 60 else 1.0
        sc = (float(r.get("rrf", 0.0)) + 0.015) * snow_w * ch_w * role_w * rec_w * low_star_boost
        gem_scored.append((sc, r))
    gem_scored.sort(key=lambda x: (-x[0], x[1]["stars"], x[1]["repo"].lower()))
    gem_selected = _select_diverse(gem_scored, target_count=target_count, max_per_bucket=2)
    if gem_selected:
        lenses.append(
            {
                "id": "gems",
                "label": "冷门黑马",
                "algorithm_tag": "反星标偏差 (<150★) · 多通道 RRF · 二跳雪球加成 · 跨类限额",
                "rationale": "刻意屏蔽高星头部光环，专挑星标不高但多通道命中或由二跳雪球网络挖出的硬核新锐项目，补齐星标榜盲区。",
                "picks": _materialize_lens_picks(
                    gem_selected,
                    slot_fn=lambda r: f"{r['category'] or _ROLE_LABELS_ZH.get(r['verdict'], '冷门参考')} · 低星黑马",
                    signal_fn=lambda r: (
                        f"★{r['stars']} · "
                        + ("二跳雪球 · " if r.get("from_snowball") else "")
                        + f"{len(r.get('channels') or [])}通道 · RRF {r['rrf']:.3f}"
                    ),
                ),
            }
        )

    # Lens 4: Frontier Active / Recent Innovators (前沿活跃)
    recent_candidates = [r for r in base_pool if r.get("pushed") and not _is_archived(r)]
    if len(recent_candidates) < 4:
        recent_candidates = [r for r in base_pool if not _is_archived(r)] or base_pool

    recent_scored: list[tuple[float, dict[str, Any]]] = []
    for r in recent_candidates:
        ma = _months_ago(r)
        rec_exp = math.exp(-ma / 8.0)
        role_w = {
            "direct_peer": 1.38,
            "submodule_ref": 1.22,
            "cross_domain_ref": 1.12,
            "library_block": 0.82,
        }.get(r["verdict"], 0.75)
        seed_w = 1.15 if r.get("is_seed") else 1.0
        sc = (
            rec_exp
            * (1.0 + 2.4 * float(r.get("rrf", 0.0)))
            * role_w
            * seed_w
            * (1.0 + 0.12 * math.log10(max(0, int(r["stars"])) + 10))
        )
        recent_scored.append((sc, r))
    recent_scored.sort(key=lambda x: (-x[0], str(x[1].get("pushed", "")), -x[1]["stars"]))
    recent_selected = _select_diverse(recent_scored, target_count=target_count, max_per_bucket=2)
    if recent_selected:
        lenses.append(
            {
                "id": "recent",
                "label": "前沿活跃",
                "algorithm_tag": "近 6–12 月高频迭代 · 直接对标/模块权重 · 剔除停更仓",
                "rationale": "按近期提交活跃度与新锐架构相关度排序，过滤停更老项目，聚焦当前仍在快速演进的最新方案。",
                "picks": _materialize_lens_picks(
                    recent_selected,
                    slot_fn=lambda r: f"{r['category'] or _ROLE_LABELS_ZH.get(r['verdict'], '前沿参考')} · 近期活跃",
                    signal_fn=lambda r: f"最近推送 {r['pushed'] or '未知'} · {_ROLE_LABELS_ZH.get(r['verdict'], '核心')} · ★{r['stars']:,}",
                ),
            }
        )

    # Lens 5: Modular Building Blocks & Cross-Domain Refs (可拆解积木)
    mod_candidates = [
        r for r in repos_out if r.get("verdict") in ("submodule_ref", "cross_domain_ref", "library_block")
    ]
    if len(mod_candidates) < 4:
        mod_candidates = [r for r in base_pool if len(r.get("paths") or []) >= 2] or base_pool

    mod_scored: list[tuple[float, dict[str, Any]]] = []
    for r in mod_candidates:
        role_w = {
            "submodule_ref": 1.42,
            "cross_domain_ref": 1.32,
            "library_block": 1.12,
        }.get(r["verdict"], 0.85)
        path_w = 1.25 if len(r.get("paths") or []) >= 2 else 0.92
        lic_w = 1.1 if r.get("has_license") else 0.88
        sc = (
            role_w
            * path_w
            * lic_w
            * (1.0 + 2.0 * float(r.get("rrf", 0.0)))
            * (1.0 + 0.22 * math.log10(max(0, int(r["stars"])) + 10))
        )
        mod_scored.append((sc, r))
    mod_scored.sort(key=lambda x: (-x[0], -x[1]["stars"], x[1]["repo"].lower()))
    mod_selected = _select_diverse(mod_scored, target_count=target_count, max_per_bucket=2)
    if mod_selected:
        lenses.append(
            {
                "id": "modular",
                "label": "可拆解积木",
                "algorithm_tag": "局部模块 / 跨界同构 / 底层组件 · 清晰可检出路径",
                "rationale": "面向不想照搬整套大框架、只想借用单个插件、MCP 桥接、评测集或底层引擎的二次开发场景。",
                "picks": _materialize_lens_picks(
                    mod_selected,
                    slot_fn=lambda r: f"{r['category'] or '组件参考'} · {_ROLE_LABELS_ZH.get(r['verdict'], '模块积木')}",
                    signal_fn=lambda r: f"{_ROLE_LABELS_ZH.get(r['verdict'], '模块')} · {len(r.get('paths') or [])} 条关键路径 · ★{r['stars']:,}",
                ),
            }
        )

    # Optional extra custom lenses supplied by LLM Curator
    existing_ids = {ly["id"] for ly in lenses}
    for extra in curated_doc.extra_lenses:
        if not extra.picks or extra.id in existing_ids:
            continue
        extra_picks_out: list[dict[str, Any]] = []
        for idx, p in enumerate(extra.picks[:10], start=1):
            rl = p.repo_full_name.lower()
            base = repos_index.get(rl)
            if base is None:
                rec = repos_map.get(rl) or RepoRecord(repo_full_name=p.repo_full_name)
                hits = hits_grouped.get(rl, [])
                base = {
                    "repo": rec.repo_full_name,
                    "url": rec.html_url or f"https://github.com/{rec.repo_full_name}",
                    "stars": rec.stars,
                    "lang": rec.primary_lang or "",
                    "license": rec.license_spdx or "无协议",
                    "has_license": bool(rec.license_spdx and rec.license_spdx.upper() not in {"NOASSERTION", "NONE"}),
                    "pushed": (rec.pushed_at or "")[:7],
                    "readme_len": rec.readme_length,
                    "risk_tags": _compact_risk_tags(rec),
                    "channels": sorted({str(h["channel"]) for h in hits}),
                    "paths": filter_signal_tree_entries(rec.root_entries, limit=4),
                    "verdict": "direct_peer",
                    "category": "",
                    "subtasks": [],
                }
            extra_picks_out.append(
                _enrich_pick_dict(
                    idx,
                    base,
                    slot_label=p.slot_label or extra.label,
                    fit_reason=p.fit_reason,
                    takeaway_paths=p.takeaway_paths,
                    caveat=p.caveat,
                    rank_signal=extra.algorithm_tag or "专题定制策展",
                )
            )
        lenses.append(
            {
                "id": extra.id,
                "label": extra.label,
                "algorithm_tag": extra.algorithm_tag or "LLM 专题策展",
                "rationale": extra.rationale or "按专项视角从合格库中定制精选。",
                "picks": extra_picks_out,
            }
        )
        existing_ids.add(extra.id)

    # Cross-lens consensus annotations: which lenses surfaced each repo?
    repo_to_lenses: dict[str, list[str]] = {}
    for ly in lenses:
        lbl = ly["label"]
        for p in ly["picks"]:
            rl = p["repo"].lower()
            lst = repo_to_lenses.setdefault(rl, [])
            if lbl not in lst:
                lst.append(lbl)

    for ly in lenses:
        for p in ly["picks"]:
            p["matched_lenses"] = list(repo_to_lenses.get(p["repo"].lower(), [ly["label"]]))

    return lenses


def build_report_payload(
    session: dict[str, Any],
    matrix: QueryMatrix | None,
    repos_map: dict[str, RepoRecord],
    hits_grouped: dict[str, list[dict[str, Any]]],
    evals: dict[str, EvaluationRecord],
    convergence: ConvergenceMetrics,
    checkouts: dict[str, dict[str, Any]],
    curated: CuratedPicksDoc | None = None,
) -> dict[str, Any]:
    """Assemble the complete structured JSON payload embedded into the HTML report."""
    goal = session.get("goal_text", "GitHub 开源参考检索")
    sid = session.get("session_id", "")
    rounds = int(session.get("round_count", 1))

    total_touched = len(hits_grouped)
    junk_counts: Counter[str] = Counter()
    for rl in hits_grouped:
        rec = repos_map.get(rl)
        if rec and rec.junk_status != "ok":
            junk_counts[rec.junk_status] += 1
    total_junk = sum(junk_counts.values())
    total_reviewed = len(evals)

    valuable_evals = [e for e in evals.values() if e.verdict in VALUABLE_VERDICTS]
    core_evals = [e for e in valuable_evals if e.verdict in CORE_VERDICTS]
    backup_evals = [e for e in valuable_evals if e.verdict == "qualified_backup"]

    has_explicit_curator = bool(curated is not None and curated.picks)
    if not has_explicit_curator:
        curated_doc = _auto_curate_picks(goal, matrix, repos_map, hits_grouped, core_evals)
    else:
        assert curated is not None
        # Clamp strictly to at most 10 spotlight picks per lens on Page 1
        curated_doc = curated.model_copy(update={"picks": curated.picks[:10]})

    # Build serialized repo list (all valuable repos — zero blind drop)
    repos_out: list[dict[str, Any]] = []
    repos_index: dict[str, dict[str, Any]] = {}
    for ev in valuable_evals:
        rl = ev.repo_full_name.lower()
        rec = repos_map.get(rl) or RepoRecord(repo_full_name=ev.repo_full_name)
        hits = hits_grouped.get(rl, [])
        channels = sorted({str(h["channel"]) for h in hits})
        rrf = compute_rrf_score(hits)[0] if hits else 0.0
        has_snowball = any(c.startswith("snowball_") for c in channels)
        co = checkouts.get(rl)
        item = {
            "repo": rec.repo_full_name,
            "url": rec.html_url or f"https://github.com/{rec.repo_full_name}",
            "stars": rec.stars,
            "lang": rec.primary_lang or "",
            "license": rec.license_spdx or "无协议",
            "has_license": bool(
                rec.license_spdx and rec.license_spdx.upper() not in {"NOASSERTION", "NONE"}
            ),
            "pushed": (rec.pushed_at or "")[:7],
            "readme_len": rec.readme_length,
            "risk_tags": _compact_risk_tags(rec),
            "verdict": ev.verdict,
            "category": (ev.category or "").strip(),
            "is_core": ev.verdict in CORE_VERDICTS,
            "is_seed": ev.is_seed,
            "round": ev.round_num,
            "subtasks": list(ev.mapped_subtasks),
            "paths": _default_takeaway_paths(rec, ev),
            "note": ev.reference_note or rec.description or "",
            "desc": rec.description or "",
            "topics": list(rec.topics[:8]),
            "channels": channels,
            "rrf": round(rrf, 4),
            "from_snowball": has_snowball,
            "checkout_path": co["local_path"] if co else "",
        }
        repos_out.append(item)
        repos_index[rl] = item

    # Sort full ledger by core-first -> RRF -> stars
    role_rank = {
        "direct_peer": 0,
        "submodule_ref": 1,
        "cross_domain_ref": 2,
        "library_block": 3,
        "qualified_backup": 4,
    }
    repos_out.sort(key=lambda x: (role_rank.get(x["verdict"], 9), -x["rrf"], -x["stars"], x["repo"].lower()))

    # Enrich curated primary picks with full repo metadata
    picks_out: list[dict[str, Any]] = []
    for idx, p in enumerate(curated_doc.picks, start=1):
        rl = p.repo_full_name.lower()
        base = repos_index.get(rl)
        if base is None:
            rec = repos_map.get(rl) or RepoRecord(repo_full_name=p.repo_full_name)
            hits = hits_grouped.get(rl, [])
            channels = sorted({str(h["channel"]) for h in hits})
            base = {
                "repo": rec.repo_full_name,
                "url": rec.html_url or f"https://github.com/{rec.repo_full_name}",
                "stars": rec.stars,
                "lang": rec.primary_lang or "",
                "license": rec.license_spdx or "无协议",
                "has_license": bool(
                    rec.license_spdx and rec.license_spdx.upper() not in {"NOASSERTION", "NONE"}
                ),
                "pushed": (rec.pushed_at or "")[:7],
                "readme_len": rec.readme_length,
                "risk_tags": _compact_risk_tags(rec),
                "channels": channels,
                "paths": filter_signal_tree_entries(rec.root_entries, limit=4),
                "verdict": "direct_peer",
                "category": "",
                "subtasks": [],
            }
        picks_out.append(
            _enrich_pick_dict(
                idx,
                base,
                slot_label=p.slot_label or "推荐参考",
                fit_reason=p.fit_reason,
                takeaway_paths=p.takeaway_paths or base.get("paths") or [],
                caveat=p.caveat,
            )
        )

    # Assemble multi-dimensional recommendation lenses
    pick_lenses = _build_multi_lens_picks(
        curated_doc=curated_doc,
        has_explicit_curator=has_explicit_curator,
        repos_out=repos_out,
        repos_index=repos_index,
        repos_map=repos_map,
        hits_grouped=hits_grouped,
        primary_picks_out=picks_out,
    )
    unique_curated_repos = {
        p["repo"].lower() for ly in pick_lenses for p in ly.get("picks", [])
    }

    # Channel contribution audit
    ch_unique: dict[str, set[str]] = {}
    ch_valuable: dict[str, set[str]] = {}
    valuable_lowers = set(repos_index.keys())
    for rl, hlist in hits_grouped.items():
        for h in hlist:
            ch = str(h["channel"])
            ch_unique.setdefault(ch, set()).add(rl)
            if rl in valuable_lowers:
                ch_valuable.setdefault(ch, set()).add(rl)

    channel_audit = [
        {
            "channel": ch,
            "touched": len(rset),
            "valuable": len(ch_valuable.get(ch, set())),
        }
        for ch, rset in sorted(ch_unique.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    ]

    subtasks_out = [
        {"id": st.id, "name": st.name, "description": st.description}
        for st in (matrix.subtasks if matrix else [])
    ]

    # LLM category breakdown across all valuable repos
    cat_counter: Counter[str] = Counter()
    for r in repos_out:
        if r["category"]:
            cat_counter[r["category"]] += 1
    categories_out = [
        {"name": name, "count": cnt}
        for name, cnt in sorted(cat_counter.items(), key=lambda kv: (-kv[1], kv[0]))
    ]

    # Active stratified landscape layers (Curator-provided or auto-synthesized from subtasks/categories)
    if curated_doc.landscape_layers:
        layers_out = [ly.model_dump() for ly in curated_doc.landscape_layers]
    else:
        layers_out = []
        if subtasks_out:
            for st in subtasks_out:
                matched = [r for r in repos_out if st["id"] in r["subtasks"]]
                if matched:
                    reps = [r["repo"] for r in sorted(matched, key=lambda x: (-int(x["is_core"]), -x["stars"]))[:3]]
                    layers_out.append(
                        {
                            "layer_name": f"{st['id']} · {st['name']}",
                            "repo_count": len(matched),
                            "summary": st["description"] or f"涵盖 {len(matched)} 个相关开源仓库。",
                            "representatives": reps,
                            "filter_subtask": st["id"],
                            "filter_category": "",
                        }
                    )
        elif categories_out:
            for citem in categories_out[:6]:
                matched = [r for r in repos_out if r["category"] == citem["name"]]
                reps = [r["repo"] for r in sorted(matched, key=lambda x: -x["stars"])[:3]]
                layers_out.append(
                    {
                        "layer_name": citem["name"],
                        "repo_count": citem["count"],
                        "summary": f"LLM 自动归类共 {citem['count']} 仓。",
                        "representatives": reps,
                        "filter_subtask": "",
                        "filter_category": citem["name"],
                    }
                )

    return {
        "meta": {
            "session_id": sid,
            "title": curated_doc.title or goal,
            "goal": goal,
            "generated_date": datetime.now().strftime("%Y-%m-%d"),
            "rounds": rounds,
            "convergence_reason": convergence.reason,
            "converged": convergence.converged,
            "marginal_gain_pct": round(convergence.marginal_gain * 100, 1),
            "total_touched": total_touched,
            "total_junk": total_junk,
            "junk_breakdown": dict(junk_counts),
            "total_reviewed": total_reviewed,
            "total_valuable": len(valuable_evals),
            "total_core": len(core_evals),
            "total_backup": len(backup_evals),
        },
        "strategy_note": curated_doc.strategy_note,
        "landscape_layers": layers_out,
        "picks": picks_out,
        "pick_lenses": pick_lenses,
        "unique_curated_count": len(unique_curated_repos),
        "subtasks": subtasks_out,
        "categories": categories_out,
        "repos": repos_out,
        "channels": channel_audit,
    }


def render_battle_map_html(
    session: dict[str, Any],
    matrix: QueryMatrix | None,
    repos_map: dict[str, RepoRecord],
    hits_grouped: dict[str, list[dict[str, Any]]],
    evals: dict[str, EvaluationRecord],
    convergence: ConvergenceMetrics,
    checkouts: dict[str, dict[str, Any]],
    curated: CuratedPicksDoc | None = None,
) -> str:
    """Render a self-contained offline studio HTML report (multi-lens picks + full sub-pages)."""
    payload = build_report_payload(
        session=session,
        matrix=matrix,
        repos_map=repos_map,
        hits_grouped=hits_grouped,
        evals=evals,
        convergence=convergence,
        checkouts=checkouts,
        curated=curated,
    )
    page_title = html.escape(f"{payload['meta']['title']} · GitScope 选型简报")
    json_blob = _safe_json_for_script(payload)
    return HTML_TEMPLATE.replace("__PAGE_TITLE__", page_title).replace("__PAYLOAD_JSON__", json_blob)
