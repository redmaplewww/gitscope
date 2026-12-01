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
from collections import Counter
from datetime import datetime
from typing import Any

from gh_ref.db import CORE_VERDICTS, VALUABLE_VERDICTS
from gh_ref.models import (
    ConvergenceMetrics,
    CuratedPick,
    CuratedPicksDoc,
    EvaluationRecord,
    QueryMatrix,
    RepoRecord,
)
from gh_ref.profiler.fingerprint_card import compute_rrf_score, filter_signal_tree_entries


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

    if curated is None or not curated.picks:
        curated_doc = _auto_curate_picks(goal, matrix, repos_map, hits_grouped, core_evals)
    else:
        # Clamp strictly to at most 10 spotlight picks on Page 1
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

    # Enrich curated picks with full repo metadata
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
                "pushed": (rec.pushed_at or "")[:7],
                "risk_tags": _compact_risk_tags(rec),
                "channels": channels,
                "paths": filter_signal_tree_entries(rec.root_entries, limit=4),
                "verdict": "direct_peer",
                "subtasks": [],
            }
        picks_out.append(
            {
                "index": idx,
                "repo": base["repo"],
                "url": base["url"],
                "slot_label": p.slot_label or "推荐参考",
                "fit_reason": p.fit_reason,
                "takeaway_paths": p.takeaway_paths or base.get("paths") or [],
                "caveat": p.caveat,
                "stars": base["stars"],
                "lang": base["lang"],
                "license": base["license"],
                "pushed": base["pushed"],
                "risk_tags": base["risk_tags"],
                "channels": base["channels"],
                "verdict": base["verdict"],
                "subtasks": base["subtasks"],
            }
        )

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
        "subtasks": subtasks_out,
        "categories": categories_out,
        "repos": repos_out,
        "channels": channel_audit,
    }


_HTML_TEMPLATE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>__PAGE_TITLE__</title>
<style>
  :root {
    --bg: #FAF9F6;
    --surface: #F2F0EA;
    --surface-hover: #ECE9E1;
    --border: #E2DFD7;
    --border-strong: #C9C5B9;
    --ink: #18181B;
    --ink-2: #4A4A4F;
    --ink-3: #71717A;
    --accent: #1D3557;
    --accent-soft: #EBF0F6;
    --warn-ink: #9A3412;
    --warn-bg: #FEF2EE;
    --warn-border: #F4CFC4;
    --font-sans: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei UI", "Inter", "Segoe UI", sans-serif;
    --font-mono: "JetBrains Mono", "Cascadia Code", "SF Mono", "Menlo", "Consolas", monospace;
  }

  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: var(--font-sans);
    font-size: 15px;
    line-height: 1.65;
    -webkit-font-smoothing: antialiased;
  }

  a { color: var(--accent); text-decoration: none; }
  a:hover { text-decoration: underline; }

  .shell {
    max-width: 1140px;
    margin: 0 auto;
    padding: 32px 28px 96px;
  }
  .shell.narrow-view {
    max-width: 820px;
  }

  /* Masthead */
  .masthead {
    padding-bottom: 18px;
    border-bottom: 1px solid var(--border);
  }
  .eyebrow {
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--ink-3);
    letter-spacing: 0.02em;
    margin-bottom: 6px;
  }
  .doc-title {
    margin: 0 0 10px;
    font-size: 24px;
    font-weight: 650;
    line-height: 1.3;
    letter-spacing: -0.015em;
    color: var(--ink);
  }
  .meta-strip {
    display: flex;
    flex-wrap: wrap;
    gap: 6px 14px;
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--ink-2);
  }
  .meta-strip span::after {
    content: "·";
    margin-left: 14px;
    color: var(--border-strong);
  }
  .meta-strip span:last-child::after { content: ""; margin: 0; }

  /* Tabs */
  .nav-tabs {
    display: flex;
    flex-wrap: wrap;
    gap: 4px 24px;
    border-bottom: 1px solid var(--border);
    margin: 0 0 28px;
    padding: 0;
    list-style: none;
  }
  .nav-tab {
    background: none;
    border: none;
    border-bottom: 2px solid transparent;
    padding: 12px 2px 10px;
    font-family: var(--font-sans);
    font-size: 14px;
    font-weight: 500;
    color: var(--ink-3);
    cursor: pointer;
    margin-bottom: -1px;
    transition: color 0.12s ease, border-color 0.12s ease;
  }
  .nav-tab:hover { color: var(--ink); }
  .nav-tab.active {
    color: var(--accent);
    border-bottom-color: var(--accent);
    font-weight: 600;
  }
  .tab-count {
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--ink-3);
    margin-left: 5px;
  }
  .nav-tab.active .tab-count { color: var(--accent); }

  /* Page 1: Editorial Picks */
  .strategy-box {
    background: var(--surface);
    border-left: 2px solid var(--accent);
    padding: 14px 18px;
    margin-bottom: 28px;
  }
  .strategy-label {
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--accent);
    margin-bottom: 4px;
  }
  .strategy-text {
    margin: 0;
    color: var(--ink);
    font-size: 14.5px;
  }

  /* Page 1 Active Stratified Landscape Table */
  .landscape-sec {
    margin-bottom: 30px;
  }
  .landscape-heading {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin: 0 0 8px;
  }
  .landscape-heading h2 {
    margin: 0;
    font-size: 13px;
    font-family: var(--font-mono);
    font-weight: 600;
    color: var(--ink-2);
    letter-spacing: 0.03em;
  }
  .landscape-table {
    width: 100%;
    border-collapse: collapse;
    border-top: 1px solid var(--border-strong);
    font-size: 13.5px;
  }
  .landscape-table td {
    padding: 9px 8px 9px 0;
    border-bottom: 1px solid var(--border);
    vertical-align: top;
  }
  .landscape-name {
    font-weight: 600;
    color: var(--ink);
    white-space: nowrap;
    padding-right: 12px;
  }
  .landscape-cnt {
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--accent);
    white-space: nowrap;
    padding-right: 12px;
  }
  .landscape-desc {
    color: var(--ink-2);
  }
  .landscape-reps {
    display: block;
    font-family: var(--font-mono);
    font-size: 11.5px;
    color: var(--ink-3);
    margin-top: 2px;
  }
  .landscape-jump {
    background: none;
    border: none;
    padding: 0;
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--accent);
    cursor: pointer;
    white-space: nowrap;
  }
  .landscape-jump:hover { text-decoration: underline; }
  .cat-chip {
    display: inline-block;
    font-family: var(--font-mono);
    font-size: 11px;
    padding: 1px 6px;
    border-radius: 2px;
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--ink-2);
    margin-top: 3px;
  }

  .pick-list {
    display: flex;
    flex-direction: column;
  }
  .pick-item {
    padding: 22px 0;
    border-bottom: 1px solid var(--border);
  }
  .pick-item:first-child { padding-top: 4px; }
  .pick-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
  }
  .pick-left {
    display: flex;
    align-items: baseline;
    gap: 10px;
    flex-wrap: wrap;
  }
  .pick-num {
    font-family: var(--font-mono);
    font-size: 13px;
    font-weight: 600;
    color: var(--accent);
    min-width: 24px;
  }
  .pick-slot {
    font-size: 13px;
    font-weight: 600;
    color: var(--ink-2);
  }
  .pick-repo-row {
    margin: 4px 0 6px 34px;
    display: flex;
    align-items: baseline;
    flex-wrap: wrap;
    gap: 8px 12px;
  }
  .pick-repo-link {
    font-family: var(--font-mono);
    font-size: 16px;
    font-weight: 600;
    color: var(--ink);
  }
  .pick-repo-link:hover { color: var(--accent); }
  .pick-repo-link .arrow {
    font-size: 13px;
    color: var(--ink-3);
    margin-left: 3px;
  }
  .pick-stats {
    margin: 0 0 12px 34px;
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--ink-3);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px 10px;
  }
  .risk-tag {
    display: inline-block;
    font-family: var(--font-mono);
    font-size: 11px;
    line-height: 1.3;
    padding: 1px 6px;
    border-radius: 2px;
    color: var(--warn-ink);
    background: var(--warn-bg);
    border: 1px solid var(--warn-border);
  }
  .pick-body {
    margin-left: 34px;
    display: grid;
    grid-template-columns: 74px 1fr;
    gap: 7px 12px;
    font-size: 14px;
  }
  .pick-k {
    color: var(--ink-3);
    font-size: 13px;
    padding-top: 1px;
  }
  .pick-v { color: var(--ink); }
  .pick-v.caveat { color: var(--ink-2); }
  .path-list {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .path-chip {
    font-family: var(--font-mono);
    font-size: 12px;
    background: var(--surface);
    border: 1px solid var(--border);
    padding: 1px 7px;
    border-radius: 2px;
    color: var(--ink-2);
  }
  .check-toggle {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--ink-3);
    cursor: pointer;
    user-select: none;
  }
  .check-toggle input { accent-color: var(--accent); cursor: pointer; }
  .check-toggle:hover { color: var(--ink); }

  .picks-footer {
    margin-top: 26px;
    padding-top: 16px;
    display: flex;
    flex-wrap: wrap;
    gap: 12px 24px;
    align-items: center;
    font-size: 14px;
    color: var(--ink-2);
  }
  .text-link-btn {
    background: none;
    border: none;
    padding: 0;
    color: var(--accent);
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    text-decoration: underline;
    text-underline-offset: 3px;
  }

  /* Subtask Pills & Filters */
  .sub-filter-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 20px;
  }
  .pill-btn {
    background: transparent;
    border: 1px solid var(--border-strong);
    color: var(--ink-2);
    padding: 5px 12px;
    font-size: 13px;
    border-radius: 2px;
    cursor: pointer;
    font-family: var(--font-sans);
  }
  .pill-btn:hover { background: var(--surface); color: var(--ink); }
  .pill-btn.active {
    background: var(--accent);
    border-color: var(--accent);
    color: #FFFFFF;
  }

  .section-block {
    margin-bottom: 34px;
  }
  .section-title {
    margin: 0 0 4px;
    font-size: 17px;
    font-weight: 600;
    color: var(--ink);
  }
  .section-desc {
    margin: 0 0 12px;
    font-size: 13.5px;
    color: var(--ink-2);
  }

  /* Ledger Filter Toolbar */
  .toolbar {
    display: flex;
    flex-wrap: wrap;
    gap: 10px 14px;
    align-items: center;
    padding: 12px 14px;
    background: var(--surface);
    border: 1px solid var(--border);
    margin-bottom: 16px;
  }
  .search-input {
    flex: 1 1 240px;
    min-width: 200px;
    padding: 7px 10px;
    font-size: 13.5px;
    font-family: var(--font-sans);
    background: var(--bg);
    border: 1px solid var(--border-strong);
    border-radius: 2px;
    color: var(--ink);
  }
  .search-input:focus { outline: 1px solid var(--accent); border-color: var(--accent); }
  .select-ctrl {
    padding: 7px 10px;
    font-size: 13px;
    background: var(--bg);
    border: 1px solid var(--border-strong);
    border-radius: 2px;
    color: var(--ink);
    font-family: var(--font-sans);
  }
  .filter-checks {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    font-size: 13px;
    color: var(--ink-2);
    width: 100%;
    padding-top: 4px;
    border-top: 1px solid var(--border);
  }
  .filter-checks label {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    cursor: pointer;
  }
  .filter-checks input { accent-color: var(--accent); }

  /* Compact Data Table */
  .table-wrap {
    overflow-x: auto;
    border-top: 1px solid var(--border-strong);
  }
  table.data-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13.5px;
  }
  table.data-table th {
    text-align: left;
    font-family: var(--font-mono);
    font-size: 11.5px;
    font-weight: 600;
    color: var(--ink-3);
    padding: 9px 10px;
    border-bottom: 1px solid var(--border-strong);
    white-space: nowrap;
  }
  table.data-table td {
    padding: 9px 10px;
    border-bottom: 1px solid var(--border);
    vertical-align: top;
  }
  table.data-table tbody tr:hover { background: var(--surface); }
  .td-repo {
    font-family: var(--font-mono);
    font-size: 13px;
    font-weight: 600;
    white-space: nowrap;
  }
  .td-meta {
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--ink-2);
    white-space: nowrap;
  }
  .td-role {
    font-family: var(--font-mono);
    font-size: 11.5px;
    color: var(--ink-2);
    white-space: nowrap;
  }
  .td-note {
    color: var(--ink);
    max-width: 520px;
  }
  .sub-meta {
    display: block;
    font-family: var(--font-mono);
    font-size: 11.5px;
    color: var(--ink-3);
    margin-top: 3px;
  }
  .load-more-row {
    text-align: center;
    padding: 16px 0;
  }

  /* Audit View */
  .audit-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 12px;
    margin-bottom: 26px;
  }
  .audit-stat {
    border: 1px solid var(--border);
    background: var(--surface);
    padding: 12px 14px;
  }
  .audit-stat-k {
    font-family: var(--font-mono);
    font-size: 11.5px;
    color: var(--ink-3);
  }
  .audit-stat-v {
    font-family: var(--font-mono);
    font-size: 20px;
    font-weight: 600;
    color: var(--ink);
    margin-top: 2px;
  }
  .bar-track {
    width: 140px;
    height: 6px;
    background: var(--border);
    display: inline-block;
    vertical-align: middle;
    margin-right: 8px;
  }
  .bar-fill {
    height: 100%;
    background: var(--accent);
  }
  .cmd-box {
    background: var(--surface);
    border: 1px solid var(--border);
    padding: 12px 14px;
    font-family: var(--font-mono);
    font-size: 12.5px;
    color: var(--ink);
    white-space: pre-wrap;
    word-break: break-all;
  }

  /* Floating Selection Dock */
  .dock {
    position: fixed;
    left: 0;
    right: 0;
    bottom: 0;
    background: #18181B;
    color: #FAF9F6;
    border-top: 1px solid #3F3F46;
    padding: 12px 24px;
    display: none;
    z-index: 50;
  }
  .dock.visible { display: block; }
  .dock-inner {
    max-width: 1140px;
    margin: 0 auto;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px 18px;
  }
  .dock-info {
    font-family: var(--font-mono);
    font-size: 12.5px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
  }
  .dock-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .dock-btn {
    background: #FAF9F6;
    color: #18181B;
    border: none;
    padding: 6px 12px;
    font-family: var(--font-mono);
    font-size: 12px;
    font-weight: 600;
    border-radius: 2px;
    cursor: pointer;
  }
  .dock-btn:hover { background: #E4E4E7; }
  .dock-btn.secondary {
    background: transparent;
    color: #D4D4D8;
    border: 1px solid #52525B;
  }
  .dock-btn.secondary:hover { color: #FFFFFF; border-color: #A1A1AA; }

  @media (max-width: 680px) {
    .shell { padding: 20px 16px 96px; }
    .pick-repo-row, .pick-stats, .pick-body { margin-left: 0; }
    .pick-body { grid-template-columns: 1fr; gap: 2px; }
    .pick-k { margin-top: 6px; font-weight: 600; }
  }
</style>
</head>
<body>
<div id="shell" class="shell narrow-view">
  <header class="masthead">
    <div class="eyebrow" id="eyebrow">GitScope · 开源参考选型简报</div>
    <h1 class="doc-title" id="doc-title"></h1>
    <div class="meta-strip" id="meta-strip"></div>
  </header>

  <nav aria-label="视图切换">
    <ul class="nav-tabs" id="nav-tabs"></ul>
  </nav>

  <main id="view-root"></main>
</div>

<div class="dock" id="selection-dock">
  <div class="dock-inner">
    <div class="dock-info" id="dock-info"></div>
    <div class="dock-actions">
      <button class="dock-btn" id="btn-copy-checkout">复制稀疏检出命令</button>
      <button class="dock-btn secondary" id="btn-copy-pursue">复制定向追击命令</button>
      <button class="dock-btn secondary" id="btn-clear-sel">清空</button>
    </div>
  </div>
</div>

<script id="gh-ref-data" type="application/json">__PAYLOAD_JSON__</script>
<script>
(function () {
  const DATA = JSON.parse(document.getElementById("gh-ref-data").textContent);
  const ROLE_TEXT = {
    direct_peer: "直接对标",
    submodule_ref: "局部模块",
    cross_domain_ref: "跨界同构",
    library_block: "底层积木",
    qualified_backup: "长尾备查"
  };

  const state = {
    tab: "picks",
    subtaskFilter: "ALL",
    q: "",
    tier: "all",
    role: "all",
    category: "all",
    sort: "default",
    onlyLowStar: false,
    onlyZeroReadme: false,
    onlySnowball: false,
    hideNoLicense: false,
    ledgerLimit: 100,
    selected: new Set()
  };

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function safeUrl(u) {
    const s = String(u || "");
    return /^https?:\/\//i.test(s) ? s : "#";
  }

  function fmtStars(n) {
    const num = Number(n || 0);
    return num >= 1000 ? num.toLocaleString("en-US") : String(num);
  }

  function pad2(n) {
    return n < 10 ? "0" + n : String(n);
  }

  function renderMasthead() {
    const m = DATA.meta;
    document.getElementById("eyebrow").textContent =
      "GitScope · " + m.session_id + " · " + m.generated_date;
    document.getElementById("doc-title").textContent = m.title;
    const convTxt = m.converged
      ? m.rounds + " 轮收敛 (" + m.marginal_gain_pct + "%)"
      : m.rounds + " 轮探索 (增量 " + m.marginal_gain_pct + "%)";
    document.getElementById("meta-strip").innerHTML = [
      "触达 " + m.total_touched + " 仓",
      "全量审阅 " + m.total_reviewed + " 仓",
      "保留合格 " + m.total_valuable + " 仓（核心 " + m.total_core + " + 备查 " + m.total_backup + "）",
      convTxt
    ].map(t => "<span>" + esc(t) + "</span>").join("");
  }

  function renderTabs() {
    const tabs = [
      { id: "picks", label: "精选推荐", count: DATA.picks.length },
      { id: "subtasks", label: "子任务矩阵", count: DATA.subtasks.length || DATA.meta.total_core },
      { id: "all", label: "全部候选台账", count: DATA.repos.length },
      { id: "audit", label: "召回与覆盖审计", count: DATA.channels.length }
    ];
    const ul = document.getElementById("nav-tabs");
    ul.innerHTML = tabs.map(t =>
      '<li><button class="nav-tab ' + (state.tab === t.id ? "active" : "") + '" data-tab="' + t.id + '">' +
      esc(t.label) + '<span class="tab-count">' + esc(t.count) + '</span></button></li>'
    ).join("");
    ul.querySelectorAll(".nav-tab").forEach(btn => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });
  }

  function switchTab(tab) {
    if (!["picks", "subtasks", "all", "audit"].includes(tab)) tab = "picks";
    state.tab = tab;
    if (location.hash !== "#/" + tab) {
      history.replaceState(null, "", "#/" + tab);
    }
    const shell = document.getElementById("shell");
    if (tab === "picks" || tab === "audit") {
      shell.classList.add("narrow-view");
    } else {
      shell.classList.remove("narrow-view");
    }
    renderTabs();
    renderView();
    window.scrollTo({ top: 0, behavior: "instant" });
  }

  function renderRiskTags(tags) {
    if (!tags || !tags.length) return "";
    return tags.map(t => '<span class="risk-tag">' + esc(t) + '</span>').join(" ");
  }

  function renderPicksView() {
    const strategyHtml = DATA.strategy_note
      ? '<section class="strategy-box"><div class="strategy-label">选型思路</div><p class="strategy-text">' +
        esc(DATA.strategy_note) + "</p></section>"
      : "";

    let landscapeHtml = "";
    if (DATA.landscape_layers && DATA.landscape_layers.length) {
      const lRows = DATA.landscape_layers.map((ly, idx) => {
        const repsStr = (ly.representatives && ly.representatives.length)
          ? "代表：" + ly.representatives.join(" · ")
          : "";
        return (
          '<tr>' +
            '<td class="landscape-name">' + esc(ly.layer_name) + '</td>' +
            '<td class="landscape-cnt">' + esc(ly.repo_count) + ' 仓</td>' +
            '<td class="landscape-desc">' + esc(ly.summary) +
              (repsStr ? '<span class="landscape-reps">' + esc(repsStr) + '</span>' : '') +
            '</td>' +
            '<td style="text-align:right"><button class="landscape-jump" data-lidx="' + idx + '">查看 →</button></td>' +
          '</tr>'
        );
      }).join("");
      landscapeHtml =
        '<section class="landscape-sec">' +
          '<div class="landscape-heading"><h2>全局分层汇总（共 ' + DATA.repos.length + ' 仓 · 点击直达对应分层）</h2></div>' +
          '<table class="landscape-table"><tbody>' + lRows + '</tbody></table>' +
        '</section>';
    }

    const itemsHtml = DATA.picks.map(p => {
      const checked = state.selected.has(p.repo) ? "checked" : "";
      const metaParts = [
        "★" + fmtStars(p.stars),
        p.lang || "Markdown/Docs",
        p.license || "无协议",
        p.pushed ? "更新 " + p.pushed : ""
      ].filter(Boolean).join(" · ");
      const chStr = p.channels && p.channels.length ? "通道 " + p.channels.slice(0, 3).join(", ") : "";
      const pathsHtml = (p.takeaway_paths && p.takeaway_paths.length)
        ? '<div class="path-list">' + p.takeaway_paths.map(fp => '<span class="path-chip">' + esc(fp) + '</span>').join("") + '</div>'
        : '<span style="color:var(--ink-3)">直接查看仓库根目录与 README</span>';

      return (
        '<article class="pick-item">' +
          '<div class="pick-head">' +
            '<div class="pick-left">' +
              '<span class="pick-num">' + pad2(p.index) + '</span>' +
              '<span class="pick-slot">' + esc(p.slot_label) + '</span>' +
            '</div>' +
            '<label class="check-toggle"><input type="checkbox" class="repo-check" data-repo="' + esc(p.repo) + '" ' + checked + ' /> 选入检出清单</label>' +
          '</div>' +
          '<div class="pick-repo-row">' +
            '<a class="pick-repo-link" href="' + safeUrl(p.url) + '" target="_blank" rel="noopener">' +
              esc(p.repo) + '<span class="arrow">↗</span>' +
            '</a>' +
          '</div>' +
          '<div class="pick-stats">' +
            '<span>' + esc(metaParts) + '</span>' +
            (chStr ? '<span>' + esc(chStr) + '</span>' : '') +
            renderRiskTags(p.risk_tags) +
          '</div>' +
          '<div class="pick-body">' +
            '<div class="pick-k">为何贴合</div><div class="pick-v">' + esc(p.fit_reason) + '</div>' +
            '<div class="pick-k">重点看</div><div class="pick-v">' + pathsHtml + '</div>' +
            '<div class="pick-k">注意项</div><div class="pick-v caveat">' + esc(p.caveat || "无明显硬伤，可按需借鉴。") + '</div>' +
          '</div>' +
        '</article>'
      );
    }).join("");

    const restCount = Math.max(0, DATA.repos.length - DATA.picks.length);
    const footerHtml =
      '<div class="picks-footer">' +
        '<span>其余 ' + restCount + ' 个合规仓库已归档至子页面：</span>' +
        '<button class="text-link-btn" id="go-subtasks">按子任务浏览核心仓 (' + DATA.meta.total_core + ')</button>' +
        '<button class="text-link-btn" id="go-all">筛选全部候选台账 (' + DATA.repos.length + ')</button>' +
      '</div>';

    const root = document.getElementById("view-root");
    root.innerHTML =
      strategyHtml +
      landscapeHtml +
      '<div class="landscape-heading" style="margin-bottom:4px"><h2>目标精选推荐（' + DATA.picks.length + ' 仓）</h2></div>' +
      '<section class="pick-list">' + itemsHtml + '</section>' +
      footerHtml;
    bindCheckboxes(root);
    root.querySelectorAll(".landscape-jump").forEach(btn => {
      btn.addEventListener("click", () => {
        const ly = DATA.landscape_layers[Number(btn.dataset.lidx)];
        if (!ly) return;
        if (ly.filter_category) {
          state.category = ly.filter_category;
          state.q = "";
          state.tier = "all";
          switchTab("all");
        } else if (ly.filter_subtask) {
          state.subtaskFilter = ly.filter_subtask;
          switchTab("subtasks");
        } else {
          switchTab("all");
        }
      });
    });
    document.getElementById("go-subtasks").addEventListener("click", () => switchTab("subtasks"));
    document.getElementById("go-all").addEventListener("click", () => switchTab("all"));
  }

  function renderRepoTableRows(list) {
    return list.map(r => {
      const checked = state.selected.has(r.repo) ? "checked" : "";
      const stTags = r.subtasks && r.subtasks.length ? r.subtasks.join(", ") : "—";
      const pathsTxt = r.paths && r.paths.length ? "路径: " + r.paths.slice(0, 3).join(", ") : "";
      const chTxt = r.channels && r.channels.length ? "来源: " + r.channels.slice(0, 3).join(", ") : "";
      const subLine = [pathsTxt, chTxt].filter(Boolean).join(" · ");
      return (
        '<tr>' +
          '<td><input type="checkbox" class="repo-check" data-repo="' + esc(r.repo) + '" ' + checked + ' aria-label="选择 ' + esc(r.repo) + '" /></td>' +
          '<td class="td-repo"><a href="' + safeUrl(r.url) + '" target="_blank" rel="noopener">' + esc(r.repo) + '</a>' +
            (r.risk_tags && r.risk_tags.length ? '<div style="margin-top:4px">' + renderRiskTags(r.risk_tags) + '</div>' : '') +
          '</td>' +
          '<td class="td-role">' + esc(ROLE_TEXT[r.verdict] || r.verdict) +
            '<span class="sub-meta">' + esc(stTags) + '</span>' +
            (r.category ? '<span class="cat-chip">' + esc(r.category) + '</span>' : '') +
          '</td>' +
          '<td class="td-meta">★' + fmtStars(r.stars) +
            '<span class="sub-meta">' + esc([r.lang || "—", r.license, r.pushed].filter(Boolean).join(" · ")) + '</span></td>' +
          '<td class="td-note">' + esc(r.note || r.desc) +
            (subLine ? '<span class="sub-meta">' + esc(subLine) + '</span>' : '') +
          '</td>' +
        '</tr>'
      );
    }).join("");
  }

  function renderSubtasksView() {
    const coreRepos = DATA.repos.filter(r => r.is_core);
    const subtasks = DATA.subtasks.length ? DATA.subtasks : [];
    const pills = [{ id: "ALL", label: "全部子任务 (" + coreRepos.length + ")" }].concat(
      subtasks.map(st => {
        const cnt = coreRepos.filter(r => r.subtasks.includes(st.id)).length;
        return { id: st.id, label: st.id + " · " + st.name.slice(0, 14) + " (" + cnt + ")" };
      })
    );
    const unmapped = coreRepos.filter(r => !r.subtasks || r.subtasks.length === 0);
    if (unmapped.length) {
      pills.push({ id: "UNMAPPED", label: "未挂子任务 (" + unmapped.length + ")" });
    }

    const pillsHtml = '<div class="sub-filter-bar">' + pills.map(p =>
      '<button class="pill-btn ' + (state.subtaskFilter === p.id ? "active" : "") + '" data-st="' + esc(p.id) + '">' +
      esc(p.label) + '</button>'
    ).join("") + '</div>';

    const blocks = [];
    const targetSubtasks = state.subtaskFilter === "ALL"
      ? subtasks
      : subtasks.filter(st => st.id === state.subtaskFilter);

    targetSubtasks.forEach(st => {
      const matched = coreRepos.filter(r => r.subtasks.includes(st.id));
      blocks.push(
        '<section class="section-block">' +
          '<h2 class="section-title">' + esc(st.id + " · " + st.name) + ' <span class="tab-count">(' + matched.length + ')</span></h2>' +
          (st.description ? '<p class="section-desc">' + esc(st.description) + '</p>' : '') +
          (matched.length
            ? '<div class="table-wrap"><table class="data-table"><thead><tr>' +
              '<th style="width:28px"></th><th>仓库</th><th>角色 / 子任务</th><th>星标 / 协议</th><th>参考价值与路径</th>' +
              '</tr></thead><tbody>' + renderRepoTableRows(matched) + '</tbody></table></div>'
            : '<p class="section-desc">当前子任务暂无挂载仓库。</p>') +
        '</section>'
      );
    });

    if ((state.subtaskFilter === "ALL" || state.subtaskFilter === "UNMAPPED") && unmapped.length) {
      blocks.push(
        '<section class="section-block">' +
          '<h2 class="section-title">通用 / 未单独映射子任务的核心参考 <span class="tab-count">(' + unmapped.length + ')</span></h2>' +
          '<div class="table-wrap"><table class="data-table"><thead><tr>' +
          '<th style="width:28px"></th><th>仓库</th><th>角色 / 子任务</th><th>星标 / 协议</th><th>参考价值与路径</th>' +
          '</tr></thead><tbody>' + renderRepoTableRows(unmapped) + '</tbody></table></div>' +
        '</section>'
      );
    }

    const root = document.getElementById("view-root");
    root.innerHTML = pillsHtml + blocks.join("");
    root.querySelectorAll(".pill-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        state.subtaskFilter = btn.dataset.st;
        renderSubtasksView();
      });
    });
    bindCheckboxes(root);
  }

  function getFilteredLedger() {
    const q = state.q.trim().toLowerCase();
    let list = DATA.repos.filter(r => {
      if (state.tier === "core" && !r.is_core) return false;
      if (state.tier === "backup" && r.is_core) return false;
      if (state.role !== "all" && r.verdict !== state.role) return false;
      if (state.category !== "all" && r.category !== state.category) return false;
      if (state.onlyLowStar && r.stars >= 50) return false;
      if (state.onlyZeroReadme && r.readme_len >= 200) return false;
      if (state.onlySnowball && !r.from_snowball) return false;
      if (state.hideNoLicense && !r.has_license) return false;
      if (q) {
        const hay = (
          r.repo + " " + (r.category || "") + " " + r.note + " " + r.desc + " " +
          (r.topics || []).join(" ") + " " + (r.channels || []).join(" ") + " " +
          (r.paths || []).join(" ")
        ).toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    if (state.sort === "stars") {
      list = list.slice().sort((a, b) => b.stars - a.stars);
    } else if (state.sort === "recent") {
      list = list.slice().sort((a, b) => String(b.pushed).localeCompare(String(a.pushed)));
    } else if (state.sort === "gem") {
      list = list.slice().sort((a, b) => a.stars - b.stars || b.rrf - a.rrf);
    }
    return list;
  }

  function renderLedgerView() {
    const root = document.getElementById("view-root");
    const catOpts = (DATA.categories || []).map(c =>
      '<option value="' + esc(c.name) + '"' + (state.category === c.name ? " selected" : "") + '>' +
      esc(c.name) + ' (' + c.count + ')</option>'
    ).join("");
    const catSelectHtml = (DATA.categories && DATA.categories.length)
      ? '<select id="ledger-cat" class="select-ctrl"><option value="all"' +
        (state.category === "all" ? " selected" : "") + '>全部 LLM 分类</option>' + catOpts + '</select>'
      : '';
    root.innerHTML =
      '<div class="toolbar">' +
        '<input id="ledger-search" class="search-input" type="search" placeholder="按仓库名、分类、功能描述、路径、通道搜索…（快捷键 /）" value="' + esc(state.q) + '" />' +
        catSelectHtml +
        '<select id="ledger-tier" class="select-ctrl">' +
          '<option value="all"' + (state.tier === "all" ? " selected" : "") + '>全部等级 (' + DATA.repos.length + ')</option>' +
          '<option value="core"' + (state.tier === "core" ? " selected" : "") + '>核心精选 (' + DATA.meta.total_core + ')</option>' +
          '<option value="backup"' + (state.tier === "backup" ? " selected" : "") + '>长尾备查 (' + DATA.meta.total_backup + ')</option>' +
        '</select>' +
        '<select id="ledger-role" class="select-ctrl">' +
          '<option value="all"' + (state.role === "all" ? " selected" : "") + '>全部角色</option>' +
          '<option value="direct_peer"' + (state.role === "direct_peer" ? " selected" : "") + '>直接对标</option>' +
          '<option value="submodule_ref"' + (state.role === "submodule_ref" ? " selected" : "") + '>局部模块</option>' +
          '<option value="cross_domain_ref"' + (state.role === "cross_domain_ref" ? " selected" : "") + '>跨界同构</option>' +
          '<option value="library_block"' + (state.role === "library_block" ? " selected" : "") + '>底层积木</option>' +
          '<option value="qualified_backup"' + (state.role === "qualified_backup" ? " selected" : "") + '>长尾备查</option>' +
        '</select>' +
        '<select id="ledger-sort" class="select-ctrl">' +
          '<option value="default"' + (state.sort === "default" ? " selected" : "") + '>排序：综合推荐</option>' +
          '<option value="stars"' + (state.sort === "stars" ? " selected" : "") + '>排序：星标降序</option>' +
          '<option value="recent"' + (state.sort === "recent" ? " selected" : "") + '>排序：最近更新</option>' +
          '<option value="gem"' + (state.sort === "gem" ? " selected" : "") + '>排序：冷门低星优先</option>' +
        '</select>' +
        '<div class="filter-checks">' +
          '<label><input type="checkbox" id="f-lowstar" ' + (state.onlyLowStar ? "checked" : "") + ' /> 仅看冷门 (&lt;50星)</label>' +
          '<label><input type="checkbox" id="f-zero" ' + (state.onlyZeroReadme ? "checked" : "") + ' /> 仅看极简/无README</label>' +
          '<label><input type="checkbox" id="f-snow" ' + (state.onlySnowball ? "checked" : "") + ' /> 仅看二跳滚雪球发现</label>' +
          '<label><input type="checkbox" id="f-lic" ' + (state.hideNoLicense ? "checked" : "") + ' /> 隐藏无协议仓库</label>' +
          '<span id="ledger-match-count" style="margin-left:auto;font-family:var(--font-mono);color:var(--ink-3)"></span>' +
        '</div>' +
      '</div>' +
      '<div id="ledger-table-host"></div>';

    const updateTable = () => {
      const filtered = getFilteredLedger();
      document.getElementById("ledger-match-count").textContent = "匹配 " + filtered.length + " / " + DATA.repos.length + " 仓";
      const slice = filtered.slice(0, state.ledgerLimit);
      const host = document.getElementById("ledger-table-host");
      if (!filtered.length) {
        host.innerHTML = '<p class="section-desc" style="padding:20px 0">没有符合当前筛选条件的仓库。</p>';
        return;
      }
      host.innerHTML =
        '<div class="table-wrap"><table class="data-table"><thead><tr>' +
        '<th style="width:28px"></th><th>仓库</th><th>角色 / 子任务</th><th>星标 / 协议</th><th>参考说明与捕获来源</th>' +
        '</tr></thead><tbody>' + renderRepoTableRows(slice) + '</tbody></table></div>' +
        (filtered.length > slice.length
          ? '<div class="load-more-row">' +
            '<button class="pill-btn" id="btn-more">再加载 100 条（剩余 ' + (filtered.length - slice.length) + ' 条）</button> ' +
            '<button class="pill-btn" id="btn-all-rows">展开全部 ' + filtered.length + ' 条</button></div>'
          : '');
      bindCheckboxes(host);
      const bMore = document.getElementById("btn-more");
      if (bMore) bMore.addEventListener("click", () => { state.ledgerLimit += 100; updateTable(); });
      const bAll = document.getElementById("btn-all-rows");
      if (bAll) bAll.addEventListener("click", () => { state.ledgerLimit = filtered.length; updateTable(); });
    };

    document.getElementById("ledger-search").addEventListener("input", e => { state.q = e.target.value; state.ledgerLimit = 100; updateTable(); });
    const catSel = document.getElementById("ledger-cat");
    if (catSel) catSel.addEventListener("change", e => { state.category = e.target.value; state.ledgerLimit = 100; updateTable(); });
    document.getElementById("ledger-tier").addEventListener("change", e => { state.tier = e.target.value; state.ledgerLimit = 100; updateTable(); });
    document.getElementById("ledger-role").addEventListener("change", e => { state.role = e.target.value; state.ledgerLimit = 100; updateTable(); });
    document.getElementById("ledger-sort").addEventListener("change", e => { state.sort = e.target.value; updateTable(); });
    document.getElementById("f-lowstar").addEventListener("change", e => { state.onlyLowStar = e.target.checked; state.ledgerLimit = 100; updateTable(); });
    document.getElementById("f-zero").addEventListener("change", e => { state.onlyZeroReadme = e.target.checked; state.ledgerLimit = 100; updateTable(); });
    document.getElementById("f-snow").addEventListener("change", e => { state.onlySnowball = e.target.checked; state.ledgerLimit = 100; updateTable(); });
    document.getElementById("f-lic").addEventListener("change", e => { state.hideNoLicense = e.target.checked; state.ledgerLimit = 100; updateTable(); });

    updateTable();
  }

  function renderAuditView() {
    const m = DATA.meta;
    const maxTouched = Math.max(1, ...DATA.channels.map(c => c.touched));
    const chRows = DATA.channels.map(c => {
      const pct = Math.round((c.touched / maxTouched) * 100);
      const hitRate = c.touched ? Math.round((c.valuable / c.touched) * 100) : 0;
      return (
        '<tr>' +
          '<td class="td-repo">' + esc(c.channel) + '</td>' +
          '<td class="td-meta"><span class="bar-track"><span class="bar-fill" style="width:' + pct + '%"></span></span>' + c.touched + '</td>' +
          '<td class="td-meta">' + c.valuable + '</td>' +
          '<td class="td-meta">' + hitRate + '%</td>' +
        '</tr>'
      );
    }).join("");

    const junkEntries = Object.entries(m.junk_breakdown || {});
    const junkStr = junkEntries.length
      ? junkEntries.map(([k, v]) => k + ": " + v).join(" · ")
      : "无";

    const pursueCmd = "gitscope pursue --session " + m.session_id + " --subtask S1 --seeds " +
      (DATA.picks.slice(0, 2).map(p => p.repo).join(",") || "owner/repo");

    document.getElementById("view-root").innerHTML =
      '<div class="audit-grid">' +
        '<div class="audit-stat"><div class="audit-stat-k">独立触达仓库</div><div class="audit-stat-v">' + m.total_touched + '</div></div>' +
        '<div class="audit-stat"><div class="audit-stat-k">100% 审阅非垃圾仓</div><div class="audit-stat-v">' + m.total_reviewed + '</div></div>' +
        '<div class="audit-stat"><div class="audit-stat-k">无损保留合格仓</div><div class="audit-stat-v">' + m.total_valuable + '</div></div>' +
        '<div class="audit-stat"><div class="audit-stat-k">硬红线剔除空壳/失效</div><div class="audit-stat-v">' + m.total_junk + '</div></div>' +
      '</div>' +
      '<section class="section-block">' +
        '<h2 class="section-title">收敛判定</h2>' +
        '<p class="section-desc">' + esc(m.convergence_reason) + ' · 硬红线剔除明细：' + esc(junkStr) + '</p>' +
      '</section>' +
      '<section class="section-block">' +
        '<h2 class="section-title">异构召回通道贡献</h2>' +
        '<div class="table-wrap"><table class="data-table"><thead><tr>' +
        '<th>通道名称</th><th>捕获独立仓</th><th>最终入选合格仓</th><th>有效率</th>' +
        '</tr></thead><tbody>' + chRows + '</tbody></table></div>' +
      '</section>' +
      '<section class="section-block">' +
        '<h2 class="section-title">增量定向深挖指令</h2>' +
        '<div class="cmd-box">' + esc(pursueCmd) + '</div>' +
      '</section>';
  }

  function renderView() {
    if (state.tab === "picks") renderPicksView();
    else if (state.tab === "subtasks") renderSubtasksView();
    else if (state.tab === "all") renderLedgerView();
    else renderAuditView();
  }

  function bindCheckboxes(container) {
    container.querySelectorAll(".repo-check").forEach(cb => {
      cb.addEventListener("change", () => {
        const repo = cb.dataset.repo;
        if (cb.checked) state.selected.add(repo);
        else state.selected.delete(repo);
        updateDock();
      });
    });
  }

  function updateDock() {
    const dock = document.getElementById("selection-dock");
    const n = state.selected.size;
    if (!n) {
      dock.classList.remove("visible");
      return;
    }
    dock.classList.add("visible");
    const list = Array.from(state.selected);
    const preview = list.slice(0, 3).join(", ") + (list.length > 3 ? " 等 " + list.length + " 仓" : "");
    document.getElementById("dock-info").textContent = "已选 " + n + " 个仓库：" + preview;
  }

  function copyWithFeedback(btn, text) {
    const orig = btn.textContent;
    const done = () => {
      btn.textContent = "已复制";
      setTimeout(() => { btn.textContent = orig; }, 1400);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(() => {
        window.prompt("复制以下命令：", text);
      });
    } else {
      window.prompt("复制以下命令：", text);
    }
  }

  document.getElementById("btn-copy-checkout").addEventListener("click", function () {
    const repoMap = new Map(DATA.repos.map(r => [r.repo, r]));
    const cmds = Array.from(state.selected).map(name => {
      const r = repoMap.get(name);
      const paths = (r && r.paths && r.paths.length) ? r.paths.slice(0, 3).join(",") : "SKILL.md,README.md";
      return "gitscope checkout sparse --repo " + name + ' --paths "' + paths + '"';
    });
    copyWithFeedback(this, cmds.join("\n"));
  });

  document.getElementById("btn-copy-pursue").addEventListener("click", function () {
    const seeds = Array.from(state.selected).join(",");
    const cmd = "gitscope pursue --session " + DATA.meta.session_id + " --subtask S1 --seeds " + seeds;
    copyWithFeedback(this, cmd);
  });

  document.getElementById("btn-clear-sel").addEventListener("click", function () {
    state.selected.clear();
    updateDock();
    renderView();
  });

  window.addEventListener("hashchange", () => {
    const h = location.hash.replace(/^#\/?/, "");
    if (h && h !== state.tab) switchTab(h);
  });

  window.addEventListener("keydown", e => {
    if (e.key === "/" && state.tab === "all" && document.activeElement.tagName !== "INPUT") {
      e.preventDefault();
      const el = document.getElementById("ledger-search");
      if (el) el.focus();
    }
  });

  renderMasthead();
  const initHash = location.hash.replace(/^#\/?/, "");
  switchTab(["picks", "subtasks", "all", "audit"].includes(initHash) ? initHash : "picks");
})();
</script>
</body>
</html>
"""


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
    """Render a self-contained offline editorial HTML report (5-10 spotlight picks + full sub-pages)."""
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
    return _HTML_TEMPLATE.replace("__PAGE_TITLE__", page_title).replace("__PAYLOAD_JSON__", json_blob)
