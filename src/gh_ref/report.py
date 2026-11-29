"""Dual-layer Markdown Battle Map Renderer (Global Direct Peers + Subtask-Mapped Matrix)."""

from __future__ import annotations

from collections import Counter
from typing import Any

from gh_ref.db import CORE_VERDICTS, VALUABLE_VERDICTS
from gh_ref.models import ConvergenceMetrics, EvaluationRecord, QueryMatrix, RepoRecord


def _esc_cell(text: str) -> str:
    """Escape pipe characters and newlines for clean GFM table cells."""
    return " ".join((text or "").replace("|", "\\|").splitlines()).strip()


def _repo_link(rec: RepoRecord) -> str:
    url = rec.html_url or f"https://github.com/{rec.repo_full_name}"
    return f"[{rec.repo_full_name}]({url})"


def _meta_cell(rec: RepoRecord) -> str:
    push_ym = (rec.pushed_at or "?")[:7]
    lic = rec.license_spdx or "NoLicense"
    lang = rec.primary_lang or "?"
    parts = [f"★{rec.stars}", lang, lic, push_ym]
    if rec.risk_badges:
        parts.append(" ".join(rec.risk_badges))
    return _esc_cell(" · ".join(parts))


def _paths_and_checkout_cell(
    rec: RepoRecord,
    ev: EvaluationRecord,
    checkout_info: dict[str, Any] | None,
) -> str:
    items: list[str] = []
    if ev.target_paths:
        items.append(", ".join(f"`{p}`" for p in ev.target_paths))
    if checkout_info:
        local_p = checkout_info["local_path"].lstrip("/")
        items.append(f"[本地已检出](file:///{local_p})")
    return _esc_cell(" · ".join(items)) if items else "—"


def render_battle_map_markdown(
    session: dict[str, Any],
    matrix: QueryMatrix | None,
    repos_map: dict[str, RepoRecord],
    hits_grouped: dict[str, list[dict[str, Any]]],
    evals: dict[str, EvaluationRecord],
    convergence: ConvergenceMetrics,
    checkouts: dict[str, dict[str, Any]],
) -> str:
    """Render the complete Dual-Layer Battle Map Markdown report with scannable tables."""
    goal = session.get("goal_text", "Untitled Target")
    sid = session.get("session_id", "")
    rounds = session.get("round_count", 1)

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

    lines: list[str] = [
        f"# 🗺️ 开源参考全景作战地图：{goal}",
        "",
        f"> **会话 ID**：`{sid}` · **探索轮次**：{rounds} 轮 · **收敛状态**：{convergence.reason}",
        f"> **完整性审计**：共触达 **{total_touched}** 个独立仓库，硬红线剔除空壳/模板/投毒 **{total_junk}** 个，主从大模型 100% 审阅 **{total_reviewed}** 个，保留全部合格参考 **{len(valuable_evals)}** 个（核心精选 **{len(core_evals)}** 个 + 长尾合格备查 **{len(backup_evals)}** 个）。",
        "",
    ]

    # Section 1: Global Direct Peers (Scannable Table)
    lines.append("## 一、 🎯 全貌直接对标池（Direct Peers）")
    lines.append("")
    direct_peers = [e for e in core_evals if e.verdict == "direct_peer"]
    direct_peers.sort(
        key=lambda e: -(
            repos_map.get(e.repo_full_name.lower()) or RepoRecord(repo_full_name=e.repo_full_name)
        ).stars
    )
    if direct_peers:
        lines.append("| 仓库 | 状态 / 协议 / 排雷标 | 捕获通道 & 防漏来源 | 核心参考价值 | 本地检出 |")
        lines.append("| :--- | :--- | :--- | :--- | :--- |")
        for ev in direct_peers:
            rl = ev.repo_full_name.lower()
            rec = repos_map.get(rl) or RepoRecord(repo_full_name=ev.repo_full_name)
            channels = ", ".join(sorted({h["channel"] for h in hits_grouped.get(rl, [])}))
            why = ev.why_hard_to_find or f"通道 `{channels}`"
            if channels and channels not in why:
                why = f"{why} (`{channels}`)"
            note = ev.reference_note or rec.description
            co_cell = _paths_and_checkout_cell(rec, ev, checkouts.get(rl))
            lines.append(
                f"| **{_repo_link(rec)}** | {_meta_cell(rec)} | {_esc_cell(why)} | {_esc_cell(note)} | {co_cell} |"
            )
        lines.append("")
    else:
        lines.append(
            "_未发现 100% 全流程一致的直接成品对标仓库——这恰恰说明该项目具有差异化空间，请重点查阅下方按子任务拆解的局部与跨界参考矩阵。_"
        )
        lines.append("")

    # Section 2: Subtask-Mapped Reference Matrix (Tabular per Subtask)
    lines.append("## 二、 🧩 按目标子任务拆解的参考矩阵")
    lines.append("")

    subtasks = matrix.subtasks if matrix else []
    mapped_repo_lowers: set[str] = {e.repo_full_name.lower() for e in direct_peers}

    role_badges = {
        "submodule_ref": "🧩 局部模块",
        "cross_domain_ref": "🔄 跨界同构",
        "library_block": "🧱 现成积木",
    }
    role_order = {"submodule_ref": 0, "cross_domain_ref": 1, "library_block": 2}

    for st in subtasks:
        lines.append(f"### 子任务 `{st.id}`：{st.name}")
        if st.description:
            lines.append(f"> {st.description}")
        lines.append("")

        st_evals = [
            e
            for e in core_evals
            if st.id in e.mapped_subtasks and e.verdict != "direct_peer"
        ]
        if not st_evals:
            lines.append(
                "_当前轮次暂无挂载到该子任务的专属非全貌参考，可使用下方 `gh-ref pursue` 命令定向追击。_"
            )
            lines.append("")
            continue

        st_evals.sort(
            key=lambda e: (
                role_order.get(e.verdict, 9),
                -(
                    repos_map.get(e.repo_full_name.lower())
                    or RepoRecord(repo_full_name=e.repo_full_name)
                ).stars,
            )
        )

        lines.append("| 角色 | 仓库 | 状态 / 排雷标 | 重点路径 / 本地检出 | 具体参考价值 & 捕获来源 |")
        lines.append("| :--- | :--- | :--- | :--- | :--- |")
        for ev in st_evals:
            rl = ev.repo_full_name.lower()
            mapped_repo_lowers.add(rl)
            rec = repos_map.get(rl) or RepoRecord(repo_full_name=ev.repo_full_name)
            role_txt = role_badges.get(ev.verdict, ev.verdict)
            channels = ", ".join(sorted({h["channel"] for h in hits_grouped.get(rl, [])}))
            detail = ev.reference_note or rec.description
            if ev.why_hard_to_find:
                detail = f"{detail} — *来源：{ev.why_hard_to_find}* (`{channels}`)"
            elif channels:
                detail = f"{detail} (`{channels}`)"
            lines.append(
                f"| {role_txt} | **{_repo_link(rec)}** | {_meta_cell(rec)} | "
                f"{_paths_and_checkout_cell(rec, ev, checkouts.get(rl))} | {_esc_cell(detail)} |"
            )
        lines.append("")

    # Any core references not mapped to a specific subtask
    unmapped = [
        e for e in core_evals if e.repo_full_name.lower() not in mapped_repo_lowers
    ]
    if unmapped:
        lines.append("### 通用 / 跨模块综合参考")
        lines.append("")
        lines.append("| 角色 | 仓库 | 状态 / 排雷标 | 具体参考价值 |")
        lines.append("| :--- | :--- | :--- | :--- |")
        for ev in unmapped:
            rl = ev.repo_full_name.lower()
            rec = repos_map.get(rl) or RepoRecord(repo_full_name=ev.repo_full_name)
            lines.append(
                f"| {role_badges.get(ev.verdict, ev.verdict)} | **{_repo_link(rec)}** | "
                f"{_meta_cell(rec)} | {_esc_cell(ev.reference_note or rec.description)} |"
            )
        lines.append("")

    # Section 2.5: Full Qualified Backup Ledger (Zero silent drop of Subagent-approved repos)
    if backup_evals:
        backup_evals.sort(
            key=lambda e: -(
                repos_map.get(e.repo_full_name.lower())
                or RepoRecord(repo_full_name=e.repo_full_name)
            ).stars
        )
        lines.append(f"## 三、 📚 长尾合格备查台账（Qualified Backup · 共 {len(backup_evals)} 个）")
        lines.append("")
        lines.append("<details>")
        lines.append(f"<summary>展开查看全部 {len(backup_evals)} 个经大模型确认合格的次级/长尾参考仓库（零丢弃）</summary>")
        lines.append("")
        lines.append("| 仓库 | 状态 / 排雷标 | 关联子任务 | 参考说明 |")
        lines.append("| :--- | :--- | :--- | :--- |")
        for ev in backup_evals:
            rl = ev.repo_full_name.lower()
            rec = repos_map.get(rl) or RepoRecord(repo_full_name=ev.repo_full_name)
            st_str = ", ".join(ev.mapped_subtasks) if ev.mapped_subtasks else "—"
            lines.append(
                f"| **{_repo_link(rec)}** | {_meta_cell(rec)} | {_esc_cell(st_str)} | "
                f"{_esc_cell(ev.reference_note or rec.description)} |"
            )
        lines.append("")
        lines.append("</details>")
        lines.append("")

    # Section 3/4: Channel Contribution & Convergence Audit
    sec_num = "四" if backup_evals else "三"
    lines.append(f"## {sec_num}、 📊 召回通道贡献与增量深挖审计")
    lines.append("")
    ch_unique: dict[str, set[str]] = {}
    ch_valuable: dict[str, set[str]] = {}
    valuable_set = {e.repo_full_name.lower() for e in valuable_evals}
    for rl, hlist in hits_grouped.items():
        for h in hlist:
            ch = h["channel"]
            ch_unique.setdefault(ch, set()).add(rl)
            if rl in valuable_set:
                ch_valuable.setdefault(ch, set()).add(rl)

    lines.append("| 召回通道 | 捕获独立仓库数 | 最终入选高价值参考数 |")
    lines.append("| :--- | :---: | :---: |")
    for ch, rset in sorted(ch_unique.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        val_cnt = len(ch_valuable.get(ch, set()))
        lines.append(f"| `{ch}` | {len(rset)} | {val_cnt} |")
    lines.append("")

    if junk_counts:
        junk_str = ", ".join(f"`{k}`: {v}" for k, v in junk_counts.items())
        lines.append(f"- **硬红线剔除明细**：{junk_str}")
    lines.append(
        f"- **增量定向追击指令**：如需排除已审阅仓库、以特定种子继续深挖某一子任务，可运行：\n"
        f"  ```bash\n"
        f"  gh-ref pursue --session {sid} --subtask st1 --seeds owner/repo\n"
        f"  ```"
    )
    lines.append("")
    return "\n".join(lines)
