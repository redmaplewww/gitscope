"""Typer CLI entry point for gh-ref (Host-Agent-driven high-recall GitHub reference retriever)."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from typing import Any

import typer

from gh_ref.auth import TokenPool
from gh_ref.channels import run_all_channels
from gh_ref.channels.community_links import ingest_text_as_hits
from gh_ref.db import CORE_VERDICTS, VALUABLE_VERDICTS, VERDICT_PRIORITY, StateStore
from gh_ref.http_client import AsyncAPIClient, normalize_repo_name
from gh_ref.inspector.deep_tree import deep_inspect_repo
from gh_ref.inspector.sparse_git import sparse_checkout_repo
from gh_ref.models import CuratedPicksDoc, EvaluationRecord, QueryMatrix, RepoRecord
from gh_ref.profiler.fingerprint_card import (
    build_fingerprint_cards,
    compute_rrf_score,
    filter_signal_tree_entries,
    partition_head_and_tail_shards,
)
from gh_ref.profiler.graphql_batch import profile_repos_batch
from gh_ref.report import render_battle_map_markdown
from gh_ref.report_html import render_battle_map_html
from gh_ref.snowball import run_snowball_expansion
from gh_ref.snowball.convergence import harvest_unfamiliar_terms
from gh_ref.workspace import scan_workspace

app = typer.Typer(
    name="gitscope",
    help="GitScope: High-recall GitHub open-source reference retriever for Host AI Agents.",
    no_args_is_help=True,
)
context_app = typer.Typer(help="Workspace context scanning.")
session_app = typer.Typer(help="Retrieval session lifecycle.")
recall_app = typer.Typer(help="Multi-channel recall and external text ingestion.")
candidates_app = typer.Typer(help="Fingerprint card sharding and LLM evaluation recording.")
snowball_app = typer.Typer(help="Two-hop graph snowball expansion.")
convergence_app = typer.Typer(help="Terminology harvest and marginal-gain convergence check.")
inspect_app = typer.Typer(help="Deep tree & code header inspection.")
checkout_app = typer.Typer(help="Blobless sparse git checkout.")
report_app = typer.Typer(help="Dual-layer Markdown Battle Map rendering.")

app.add_typer(context_app, name="context")
app.add_typer(session_app, name="session")
app.add_typer(recall_app, name="recall")
app.add_typer(candidates_app, name="candidates")
app.add_typer(snowball_app, name="snowball")
app.add_typer(convergence_app, name="convergence")
app.add_typer(inspect_app, name="inspect")
app.add_typer(checkout_app, name="checkout")
app.add_typer(report_app, name="report")

DEFAULT_DB = Path(".gh-ref/state.db")


def _emit_json(data: Any) -> None:
    text = json.dumps(data, ensure_ascii=False, indent=2)
    sys.stdout.buffer.write((text + "\n").encode("utf-8"))
    sys.stdout.buffer.flush()


@app.command("status")
def cmd_status() -> None:
    """Show GitHub token availability and optional external search key status."""
    pool = TokenPool()
    _emit_json(pool.status_summary())


@context_app.command("scan")
def cmd_context_scan(
    workspace: Path = typer.Option(Path("."), "--workspace", "-w", help="Workspace directory to scan"),
) -> None:
    """Scan local workspace docs and manifests for background context (never locks language)."""
    _emit_json(scan_workspace(workspace))


@session_app.command("init")
def cmd_session_init(
    goal: str = typer.Option(..., "--goal", "-g", help="Target work description"),
    workspace: Path | None = typer.Option(None, "--workspace", "-w", help="Optional workspace to scan"),
    db: Path = typer.Option(DEFAULT_DB, "--db", help="Path to SQLite state DB"),
    session_id: str | None = typer.Option(None, "--session-id", help="Optional custom session ID"),
) -> None:
    """Initialize a retrieval session in SQLite and report previously seen repos."""

    async def _run() -> dict[str, Any]:
        digest = scan_workspace(workspace) if workspace else {}
        async with StateStore(db) as store:
            sid = await store.create_session(goal, workspace_digest=digest, session_id=session_id)
            global_seen = await store.get_all_seen_repos_global(exclude_session=sid)
            return {
                "session_id": sid,
                "goal": goal,
                "db": str(db),
                "previously_seen_global_count": len(global_seen),
                "workspace_scanned": bool(workspace),
            }

    _emit_json(asyncio.run(_run()))


async def _profile_missing_repos(
    client: AsyncAPIClient,
    store: StateStore,
    repo_names: list[str],
    force_refresh: bool = False,
) -> tuple[int, int]:
    """Fetch GraphQL profiles only for repos not yet cached in SQLite."""
    unique = list({r.lower(): r for r in repo_names}.values())
    cached = {} if force_refresh else await store.get_cached_repos(unique)
    missing = [r for r in unique if r.lower() not in cached]
    if not missing:
        return 0, len(cached)
    profiled = await profile_repos_batch(client, missing)
    await store.upsert_repos(profiled)
    return len(profiled), len(cached)


@recall_app.command("run")
def cmd_recall_run(
    session: str = typer.Option(..., "--session", "-s", help="Session ID"),
    plan: Path = typer.Option(..., "--plan", "-p", help="Path to 4D QueryMatrix JSON file"),
    round_num: int | None = typer.Option(None, "--round", "-r", help="Round number (defaults to session round)"),
    exhaustive: bool = typer.Option(False, "--exhaustive", help="Exhaustive high-recall mode (no aggressive caps)"),
    channels: str | None = typer.Option(None, "--channels", help="Comma-separated subset of channels to run"),
    db: Path = typer.Option(DEFAULT_DB, "--db", help="Path to SQLite state DB"),
) -> None:
    """Run all 7 heterogeneous recall channels, GraphQL-profile new candidates, and persist hits."""
    matrix_data = json.loads(plan.read_text(encoding="utf-8"))
    matrix = QueryMatrix.model_validate(matrix_data)
    ch_set = {c.strip() for c in channels.split(",") if c.strip()} if channels else None

    async def _run() -> dict[str, Any]:
        async with StateStore(db) as store, AsyncAPIClient() as client:
            sess = await store.get_session(session)
            if not sess:
                raise typer.BadParameter(f"Session not found: {session}")
            rnum = round_num or int(sess["round_count"])
            await store.update_session_matrix(session, matrix.model_dump(), round_num=rnum)

            hits, channel_stats = await run_all_channels(
                client, matrix, exhaustive=exhaustive, channels=ch_set
            )
            inserted = await store.add_hits(session, hits, round_num=rnum)
            all_repos = await store.get_session_hit_repos(session)
            newly_profiled, reused_cache = await _profile_missing_repos(client, store, all_repos)

            return {
                "session_id": session,
                "round_num": rnum,
                "exhaustive": exhaustive,
                "raw_hits": len(hits),
                "new_hit_rows_inserted": inserted,
                "total_unique_session_repos": len(all_repos),
                "newly_profiled_repos": newly_profiled,
                "reused_cached_repos": reused_cache,
                "channel_stats": channel_stats,
            }

    _emit_json(asyncio.run(_run()))


@recall_app.command("ingest-text")
def cmd_recall_ingest_text(
    session: str = typer.Option(..., "--session", "-s", help="Session ID"),
    file: Path | None = typer.Option(None, "--file", "-f", help="Text/Markdown file containing GitHub URLs"),
    text: str | None = typer.Option(None, "--text", "-t", help="Inline text containing GitHub URLs"),
    source: str = typer.Option("host_search_web", "--source", help="Channel label for provenance"),
    query: str = typer.Option("web_community_search", "--query", "-q", help="Query label"),
    subtasks: str = typer.Option("", "--subtasks", help="Comma-separated subtask IDs"),
    round_num: int | None = typer.Option(None, "--round", "-r", help="Round number"),
    db: Path = typer.Option(DEFAULT_DB, "--db", help="Path to SQLite state DB"),
) -> None:
    """Ingest GitHub repository URLs discovered via Host `search_web` or blog/forum articles."""
    raw = ""
    if file:
        raw += file.read_text(encoding="utf-8", errors="ignore") + "\n"
    if text:
        raw += text
    if not raw.strip():
        raise typer.BadParameter("Provide either --file or --text")

    st_ids = [s.strip() for s in subtasks.split(",") if s.strip()]
    hits = ingest_text_as_hits(raw, source_label=source, query_label=query, subtask_ids=st_ids)

    async def _run() -> dict[str, Any]:
        async with StateStore(db) as store, AsyncAPIClient() as client:
            sess = await store.get_session(session)
            if not sess:
                raise typer.BadParameter(f"Session not found: {session}")
            rnum = round_num or int(sess["round_count"])
            inserted = await store.add_hits(session, hits, round_num=rnum)
            newly_profiled, reused = await _profile_missing_repos(
                client, store, [h.repo_full_name for h in hits]
            )
            return {
                "session_id": session,
                "extracted_repos": [h.repo_full_name for h in hits],
                "inserted_hits": inserted,
                "newly_profiled": newly_profiled,
                "reused_cache": reused,
            }

    _emit_json(asyncio.run(_run()))


@candidates_app.command("shard")
def cmd_candidates_shard(
    session: str = typer.Option(..., "--session", "-s", help="Session ID"),
    head_size: int = typer.Option(60, "--head-size", help="Number of top RRF cards for Host Main (fits in one 45KB read_file call)"),
    shard_size: int = typer.Option(65, "--shard-size", help="Cards per Tail Shard for parallel Subagents (fits in one 45KB read_file call)"),
    out_dir: Path = typer.Option(Path(".gh-ref/shards"), "--out-dir", help="Output directory for shard files"),
    include_evaluated: bool = typer.Option(False, "--include-evaluated", help="Include already-evaluated repos"),
    exclude_global_seen: bool = typer.Option(False, "--exclude-global-seen", help="Exclude repos evaluated in prior sessions"),
    db: Path = typer.Option(DEFAULT_DB, "--db", help="Path to SQLite state DB"),
) -> None:
    """Export RRF-ranked compact Fingerprint Cards into Head Pool + Tail Shards (zero blind drop)."""

    async def _run() -> dict[str, Any]:
        async with StateStore(db) as store:
            hits_grouped = await store.get_session_hits_grouped(session)
            all_names = [hl[0]["repo_full_name"] for hl in hits_grouped.values()]
            repos_map = await store.get_cached_repos(all_names)
            evals = await store.get_evaluations(session)
            already = set(evals.keys())
            if exclude_global_seen:
                already |= await store.get_all_seen_repos_global(exclude_session=session)

            cards, dropped = build_fingerprint_cards(
                hits_grouped,
                repos_map,
                already_evaluated=already,
                include_evaluated=include_evaluated,
            )
            head, shards = partition_head_and_tail_shards(cards, head_size=head_size, shard_size=shard_size)

            session_dir = out_dir / session
            session_dir.mkdir(parents=True, exist_ok=True)
            head_path = session_dir / "head.txt"
            head_path.write_text(
                "\n\n".join(c.to_compact_text() for c in head), encoding="utf-8"
            )

            shard_paths: list[str] = []
            for idx, shard in enumerate(shards, start=1):
                sp = session_dir / f"tail_shard_{idx:02d}.txt"
                sp.write_text("\n\n".join(c.to_compact_text() for c in shard), encoding="utf-8")
                shard_paths.append(str(sp).replace("\\", "/"))

            junk_summary: dict[str, int] = {}
            for d in dropped:
                junk_summary[d.junk_status] = junk_summary.get(d.junk_status, 0) + 1

            return {
                "session_id": session,
                "total_unreviewed_candidates": len(cards),
                "hard_dropped_junk_count": len(dropped),
                "hard_dropped_breakdown": junk_summary,
                "head_count": len(head),
                "head_file": str(head_path).replace("\\", "/"),
                "tail_shard_count": len(shards),
                "tail_shard_files": shard_paths,
            }

    _emit_json(asyncio.run(_run()))


@candidates_app.command("mark")
def cmd_candidates_mark(
    session: str = typer.Option(..., "--session", "-s", help="Session ID"),
    file: Path = typer.Option(..., "--file", "-f", help="JSON file with list of EvaluationRecord dicts"),
    round_num: int | None = typer.Option(None, "--round", "-r", help="Round number"),
    db: Path = typer.Option(DEFAULT_DB, "--db", help="Path to SQLite state DB"),
) -> None:
    """Persist Host Main or Subagent screening verdicts into SQLite."""
    raw = json.loads(file.read_text(encoding="utf-8"))
    if isinstance(raw, dict) and "evaluations" in raw:
        raw = raw["evaluations"]
    if not isinstance(raw, list):
        raise typer.BadParameter("Evaluation file must contain a JSON array or {'evaluations': [...]}")

    async def _run() -> dict[str, Any]:
        async with StateStore(db) as store:
            sess = await store.get_session(session)
            if not sess:
                raise typer.BadParameter(f"Session not found: {session}")
            rnum = round_num or int(sess["round_count"])
            records: list[EvaluationRecord] = []
            for item in raw:
                item = dict(item)
                item.setdefault("round_num", rnum)
                records.append(EvaluationRecord.model_validate(item))
            saved = await store.save_evaluations(session, records)
            conv = await store.compute_convergence(session, round_num=rnum)
            return {
                "session_id": session,
                "saved_evaluations": saved,
                "convergence": conv.model_dump(),
            }

    _emit_json(asyncio.run(_run()))


def _normalize_eval_item(raw_item: dict[str, Any], round_num: int, reviewer: str) -> dict[str, Any]:
    """Normalize canonical and compact Plan-C1 evaluation keys before Pydantic validation."""
    item = dict(raw_item)
    if "repo_full_name" not in item and "r" in item:
        item["repo_full_name"] = item.pop("r")
    if "verdict" not in item and "v" in item:
        item["verdict"] = item.pop("v")
    if "category" not in item:
        for alias in ("c", "cat"):
            if alias in item:
                item["category"] = item.pop(alias)
                break
    if "mapped_subtasks" not in item:
        for alias in ("subtask_ids", "subtasks", "s"):
            if alias in item:
                item["mapped_subtasks"] = item.pop(alias)
                break
    if "reference_note" not in item:
        for alias in ("reason", "note", "n"):
            if alias in item:
                item["reference_note"] = item.pop(alias)
                break
    if "is_seed" not in item and "seed" in item:
        item["is_seed"] = item.pop("seed")
    item.setdefault("round_num", round_num)
    item.setdefault("reviewed_by", reviewer)
    return item


@candidates_app.command("merge-shards")
def cmd_candidates_merge_shards(
    session: str = typer.Option(..., "--session", "-s", help="Session ID"),
    inputs: list[Path] = typer.Option(
        ...,
        "--input",
        "-i",
        help="Evaluation JSON files or directories containing *.json shard verdicts (repeatable)",
    ),
    round_num: int | None = typer.Option(None, "--round", "-r", help="Round number"),
    mark_unlisted_irrelevant: bool = typer.Option(
        True,
        "--mark-unlisted-irrelevant/--keep-unlisted-open",
        help="Mark unmentioned non-junk candidates from this session as irrelevant after merging all shards",
    ),
    db: Path = typer.Option(DEFAULT_DB, "--db", help="Path to SQLite state DB"),
) -> None:
    """Losslessly merge Host + all Subagent shard JSON verdict files into SQLite without dropping qualified repos."""
    files: list[Path] = []
    for p in inputs:
        if p.is_dir():
            files.extend(sorted(p.glob("*.json")))
        elif p.is_file():
            files.append(p)
    if not files:
        raise typer.BadParameter("No JSON evaluation files found in --input paths")

    async def _run() -> dict[str, Any]:
        async with StateStore(db) as store:
            sess = await store.get_session(session)
            if not sess:
                raise typer.BadParameter(f"Session not found: {session}")
            rnum = round_num or int(sess["round_count"])
            existing = await store.get_evaluations(session)

            # Deduplicate across all input files, always keeping the highest-priority verdict
            merged: dict[str, EvaluationRecord] = {}
            per_file_counts: dict[str, int] = {}
            for fp in files:
                raw = json.loads(fp.read_text(encoding="utf-8"))
                if isinstance(raw, dict) and "evaluations" in raw:
                    raw = raw["evaluations"]
                if not isinstance(raw, list):
                    continue
                count_f = 0
                for raw_item in raw:
                    if not isinstance(raw_item, dict):
                        continue
                    if not (raw_item.get("repo_full_name") or raw_item.get("r")):
                        continue
                    item = _normalize_eval_item(raw_item, rnum, fp.stem)
                    rec = EvaluationRecord.model_validate(item)
                    rl = rec.repo_full_name.lower()
                    count_f += 1
                    prev = merged.get(rl)
                    if prev is None:
                        merged[rl] = rec
                    else:
                        if VERDICT_PRIORITY.get(rec.verdict, 0) > VERDICT_PRIORITY.get(prev.verdict, 0):
                            # Preserve seed flag, category, and union subtasks/paths
                            rec.is_seed = rec.is_seed or prev.is_seed
                            if not rec.category and prev.category:
                                rec.category = prev.category
                            for st in prev.mapped_subtasks:
                                if st not in rec.mapped_subtasks:
                                    rec.mapped_subtasks.append(st)
                            for tp in prev.target_paths:
                                if tp not in rec.target_paths:
                                    rec.target_paths.append(tp)
                            merged[rl] = rec
                        else:
                            prev.is_seed = prev.is_seed or rec.is_seed
                            if not prev.category and rec.category:
                                prev.category = rec.category
                            for st in rec.mapped_subtasks:
                                if st not in prev.mapped_subtasks:
                                    prev.mapped_subtasks.append(st)
                            for tp in rec.target_paths:
                                if tp not in prev.target_paths:
                                    prev.target_paths.append(tp)
                per_file_counts[fp.name] = count_f

            # Never let a lower-priority verdict downgrade an already-saved stronger verdict
            to_save: list[EvaluationRecord] = []
            for rl, rec in merged.items():
                prev_db = existing.get(rl)
                if prev_db and VERDICT_PRIORITY.get(prev_db.verdict, 0) > VERDICT_PRIORITY.get(rec.verdict, 0):
                    continue
                to_save.append(rec)

            unlisted_marked = 0
            if mark_unlisted_irrelevant:
                hits_grouped = await store.get_session_hits_grouped(session)
                all_names = [hl[0]["repo_full_name"] for hl in hits_grouped.values()]
                repos_map = await store.get_cached_repos(all_names)
                for rl, hlist in hits_grouped.items():
                    if rl in existing or rl in merged:
                        continue
                    r_rec = repos_map.get(rl)
                    if r_rec and r_rec.junk_status != "ok":
                        continue
                    to_save.append(
                        EvaluationRecord(
                            repo_full_name=hlist[0]["repo_full_name"],
                            verdict="irrelevant",
                            reviewed_by="shard_merge_unlisted",
                            round_num=rnum,
                        )
                    )
                    unlisted_marked += 1

            saved = await store.save_evaluations(session, to_save)
            conv = await store.compute_convergence(session, round_num=rnum)
            qualified_in_merge = sum(1 for r in merged.values() if r.verdict in VALUABLE_VERDICTS)
            return {
                "session_id": session,
                "round_num": rnum,
                "input_files": per_file_counts,
                "unique_explicit_evals": len(merged),
                "qualified_preserved": qualified_in_merge,
                "unlisted_marked_irrelevant": unlisted_marked,
                "total_saved": saved,
                "convergence": conv.model_dump(),
            }

    _emit_json(asyncio.run(_run()))


def rank_snowball_seeds(
    evals: dict[str, EvaluationRecord],
    hits_grouped: dict[str, list[dict[str, Any]]],
    repos_map: dict[str, RepoRecord],
    subtask_ids: list[str] | None = None,
) -> list[str]:
    """Rank candidate snowball seeds by is_seed -> direct_peer -> orthogonal RRF -> stars.

    When `subtask_ids` is provided, round-robin interleaves top seeds across all subtasks
    first so no subdomain (e.g. microscopic MD/DFT vs macro CFD) is starved during snowball.
    """
    eligible = [
        e
        for e in evals.values()
        if e.is_seed or e.verdict in {"direct_peer", "submodule_ref", "cross_domain_ref"}
    ]

    def _sort_key(e: EvaluationRecord) -> tuple[bool, bool, float, int, str]:
        rl = e.repo_full_name.lower()
        hits = hits_grouped.get(rl) or []
        rrf = compute_rrf_score(hits)[0] if hits else 0.0
        rec = repos_map.get(rl)
        stars = rec.stars if rec else 0
        return (
            not e.is_seed,
            e.verdict != "direct_peer",
            -round(rrf, 6),
            -stars,
            rl,
        )

    ranked_all = sorted(eligible, key=_sort_key)
    if not subtask_ids:
        return [e.repo_full_name for e in ranked_all]

    # Round-robin interleave up to 3 top seeds per subtask, then append remaining globally
    out: list[str] = []
    seen: set[str] = set()
    per_st_buckets = {
        sid: [e for e in ranked_all if sid in e.mapped_subtasks]
        for sid in subtask_ids
    }
    for depth in range(3):
        for sid in subtask_ids:
            bucket = per_st_buckets[sid]
            for e in bucket:
                rl = e.repo_full_name.lower()
                if rl not in seen:
                    seen.add(rl)
                    out.append(e.repo_full_name)
                    break
    for e in ranked_all:
        rl = e.repo_full_name.lower()
        if rl not in seen:
            seen.add(rl)
            out.append(e.repo_full_name)
    return out


@snowball_app.command("run")
def cmd_snowball_run(
    session: str = typer.Option(..., "--session", "-s", help="Session ID"),
    seeds: str | None = typer.Option(None, "--seeds", help="Optional comma-separated seed owner/repo list (defaults to RRF+stars prioritized seeds/valuable repos)"),
    exhaustive: bool = typer.Option(False, "--exhaustive", help="Exhaustive snowball mode (no author star window truncation)"),
    db: Path = typer.Option(DEFAULT_DB, "--db", help="Path to SQLite state DB"),
) -> None:
    """Expand 2-hop graph from seeds (README links, author stars, co-lists, active forks) and harvest new terms."""

    async def _run() -> dict[str, Any]:
        async with StateStore(db) as store, AsyncAPIClient() as client:
            sess = await store.get_session(session)
            if not sess:
                raise typer.BadParameter(f"Session not found: {session}")
            next_round = await store.increment_round(session)
            evals = await store.get_evaluations(session)

            seed_names: list[str] = []
            if seeds:
                for s in seeds.split(","):
                    norm = normalize_repo_name(s)
                    if norm:
                        seed_names.append(norm)
            else:
                hits_grouped = await store.get_session_hits_grouped(session)
                all_eval_names = [e.repo_full_name for e in evals.values()]
                cached_eval_repos = await store.get_cached_repos(all_eval_names)
                matrix_raw_s = sess.get("query_matrix") or {}
                st_ids_for_seed = [
                    str(st.get("id"))
                    for st in (matrix_raw_s.get("subtasks") or [])
                    if isinstance(st, dict) and st.get("id")
                ]
                seed_names = rank_snowball_seeds(
                    evals, hits_grouped, cached_eval_repos, subtask_ids=st_ids_for_seed
                )

            if not seed_names:
                return {
                    "session_id": session,
                    "round_num": next_round,
                    "error": "No seed repos available. Mark seeds via `candidates mark` or pass `--seeds`.",
                }

            # Ensure seeds are profiled before expansion
            await _profile_missing_repos(client, store, seed_names)
            seed_map = await store.get_cached_repos(seed_names)
            seed_records = [seed_map[s.lower()] for s in seed_names if s.lower() in seed_map]

            hits, sb_stats = await run_snowball_expansion(
                client, store, session, seed_records, exhaustive=exhaustive
            )
            inserted = await store.add_hits(session, hits, round_num=next_round)
            newly_profiled, reused = await _profile_missing_repos(
                client, store, [h.repo_full_name for h in hits]
            )

            # Harvest unfamiliar terms from all valuable repos seen so far
            valuable_names = [
                e.repo_full_name for e in evals.values() if e.verdict in VALUABLE_VERDICTS
            ]
            val_map = await store.get_cached_repos(valuable_names)
            matrix_raw = sess.get("query_matrix") or {}
            matrix = QueryMatrix.model_validate(matrix_raw) if matrix_raw.get("goal") else None
            harvest = harvest_unfamiliar_terms(list(val_map.values()), matrix=matrix)

            return {
                "session_id": session,
                "round_num": next_round,
                "snowball_stats": sb_stats,
                "new_hit_rows_inserted": inserted,
                "newly_profiled_repos": newly_profiled,
                "reused_cached_repos": reused,
                "harvested_terms": harvest.model_dump(),
            }

    _emit_json(asyncio.run(_run()))


@convergence_app.command("check")
def cmd_convergence_check(
    session: str = typer.Option(..., "--session", "-s", help="Session ID"),
    threshold: float = typer.Option(0.05, "--threshold", help="Marginal gain convergence threshold (default 0.05)"),
    db: Path = typer.Option(DEFAULT_DB, "--db", help="Path to SQLite state DB"),
) -> None:
    """Compute marginal gain convergence and surface newly harvested unfamiliar terminology."""

    async def _run() -> dict[str, Any]:
        async with StateStore(db) as store:
            sess = await store.get_session(session)
            if not sess:
                raise typer.BadParameter(f"Session not found: {session}")
            rnum = int(sess["round_count"])
            conv = await store.compute_convergence(session, round_num=rnum, threshold=threshold)
            evals = await store.get_evaluations(session)
            valuable_names = [
                e.repo_full_name for e in evals.values() if e.verdict in VALUABLE_VERDICTS
            ]
            val_map = await store.get_cached_repos(valuable_names)
            matrix_raw = sess.get("query_matrix") or {}
            matrix = QueryMatrix.model_validate(matrix_raw) if matrix_raw.get("goal") else None
            harvest = harvest_unfamiliar_terms(list(val_map.values()), matrix=matrix)
            return {
                "session_id": session,
                "convergence": conv.model_dump(),
                "harvested_terms": harvest.model_dump(),
            }

    _emit_json(asyncio.run(_run()))


@inspect_app.command("deep")
def cmd_inspect_deep(
    repos: str = typer.Option(..., "--repos", "-r", help="Comma-separated owner/repo list to deep-inspect"),
    keywords: str = typer.Option("", "--keywords", "-k", help="Comma-separated subtask keywords for hot-subdir location"),
    max_headers: int = typer.Option(4, "--max-headers", help="Max core source files to sample headers from"),
    output: Path | None = typer.Option(None, "--output", "-o", help="Optional path to save full deep-inspection JSON and print only a compact summary to stdout"),
    db: Path = typer.Option(DEFAULT_DB, "--db", help="Path to SQLite state DB"),
) -> None:
    """Pull full recursive code tree, locate hot submodules, and sample core code headers."""
    repo_list = [normalize_repo_name(r) for r in repos.split(",")]
    clean_repos = [r for r in repo_list if r]
    kw_list = [k.strip() for k in keywords.split(",") if k.strip()]

    async def _run() -> Any:
        async with StateStore(db) as store, AsyncAPIClient() as client:
            await _profile_missing_repos(client, store, clean_repos)
            rmap = await store.get_cached_repos(clean_repos)
            out: list[dict[str, Any]] = []
            updated: list[RepoRecord] = []
            for rname in clean_repos:
                rec = rmap.get(rname.lower()) or RepoRecord(repo_full_name=rname)
                info = await deep_inspect_repo(client, rec, keywords=kw_list, max_header_files=max_headers)
                out.append(info)
                updated.append(rec)
            await store.upsert_repos(updated)
            if output is not None:
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
                return {
                    "output_path": str(output.resolve()),
                    "inspected_count": len(out),
                    "summaries": [
                        {
                            "repo": item.get("repo_full_name"),
                            "stars": item.get("stars"),
                            "code_paths": item.get("code_path_count"),
                            "hot_dirs": [d.get("dir") for d in (item.get("hot_subdirectories") or [])[:4]],
                            "sampled_files": list((item.get("sampled_code_headers") or {}).keys()),
                        }
                        for item in out
                    ],
                }
            return out

    _emit_json(asyncio.run(_run()))


@checkout_app.command("sparse")
def cmd_checkout_sparse(
    repo: str = typer.Option(..., "--repo", "-r", help="GitHub owner/repo"),
    paths: str = typer.Option(..., "--paths", "-p", help="Comma-separated subdirs/files to sparsely checkout"),
    dest_root: Path = typer.Option(Path(".gh-ref/repos"), "--dest-root", help="Cache directory for sparse checkouts"),
    db: Path = typer.Option(DEFAULT_DB, "--db", help="Path to SQLite state DB"),
) -> None:
    """Perform blobless sparse checkout (`git clone --filter=blob:none`) for selected subdirs."""
    path_list = [p.strip() for p in paths.split(",") if p.strip()]
    res = sparse_checkout_repo(repo, path_list, dest_root=dest_root)
    if res.get("ok"):
        async def _save() -> None:
            async with StateStore(db) as store:
                await store.record_sparse_checkout(
                    res["repo_full_name"], res["local_path"], res["requested_paths"]
                )

        asyncio.run(_save())
    _emit_json(res)


def build_stratified_curator_pack(
    session_id: str,
    goal_text: str,
    matrix: QueryMatrix | None,
    evals: dict[str, EvaluationRecord],
    hits_grouped: dict[str, list[dict[str, Any]]],
    rmap: dict[str, RepoRecord],
    top: int = 44,
) -> dict[str, Any]:
    """Build a subtask-stratified Curator digest + full corpus taxonomy summary.

    Guarantees balanced representation across every subtask (so one popular domain
    never crowds out microscopic/niche domains from the Curator's spotlight window).
    """
    valuable = [e for e in evals.values() if e.verdict in VALUABLE_VERDICTS]
    core = [e for e in valuable if e.verdict in CORE_VERDICTS]

    scored: list[tuple[float, EvaluationRecord, RepoRecord, list[str]]] = []
    for e in core:
        rl = e.repo_full_name.lower()
        rec = rmap.get(rl) or RepoRecord(repo_full_name=e.repo_full_name)
        hits = hits_grouped.get(rl, [])
        rrf = compute_rrf_score(hits)[0] if hits else 0.0
        chs = sorted({str(h["channel"]) for h in hits})
        bonus = (1.25 if e.is_seed else 1.0) * (1.15 if e.verdict == "direct_peer" else 1.0)
        # Mild log-like star tie-breaker so proven community flagships aren't drowned by random 0-star hits
        star_term = min(rec.stars, 3000) / 15000.0
        scored.append((rrf * bonus + star_term, e, rec, chs))
    scored.sort(key=lambda x: (-x[0], -x[2].stars, x[1].repo_full_name.lower()))

    subtask_specs = matrix.subtasks if matrix else []
    subtask_ids = [st.id for st in subtask_specs]

    # Stratified selection: guarantee balanced quota per subtask first, then fill remaining globally
    chosen: list[tuple[float, EvaluationRecord, RepoRecord, list[str]]] = []
    chosen_lowers: set[str] = set()
    if subtask_ids:
        per_st_quota = max(5, (top - 6) // max(len(subtask_ids), 1))
        for st_id in subtask_ids:
            taken = 0
            for tup in scored:
                if taken >= per_st_quota:
                    break
                rl = tup[1].repo_full_name.lower()
                if rl in chosen_lowers:
                    continue
                if st_id in tup[1].mapped_subtasks:
                    chosen.append(tup)
                    chosen_lowers.add(rl)
                    taken += 1

    # Fill remaining slots globally (including hidden 0-README / low-star high-RRF gems)
    for tup in scored:
        if len(chosen) >= top:
            break
        rl = tup[1].repo_full_name.lower()
        if rl not in chosen_lowers:
            chosen.append(tup)
            chosen_lowers.add(rl)

    # Full-corpus taxonomy overview (subtasks + LLM categories) across ALL valuable repos
    subtask_summary: list[dict[str, Any]] = []
    for st in subtask_specs:
        st_repos = [
            (e, rmap.get(e.repo_full_name.lower()) or RepoRecord(repo_full_name=e.repo_full_name))
            for e in valuable
            if st.id in e.mapped_subtasks
        ]
        st_repos.sort(key=lambda x: (x[0].verdict not in CORE_VERDICTS, -x[1].stars))
        subtask_summary.append(
            {
                "id": st.id,
                "name": st.name,
                "total_count": len(st_repos),
                "core_count": sum(1 for e, _ in st_repos if e.verdict in CORE_VERDICTS),
                "top_reps": [r.repo_full_name for _, r in st_repos[:4]],
            }
        )

    cat_groups: dict[str, list[tuple[EvaluationRecord, RepoRecord]]] = {}
    for e in valuable:
        cat = (e.category or "").strip() or "未细分"
        rec = rmap.get(e.repo_full_name.lower()) or RepoRecord(repo_full_name=e.repo_full_name)
        cat_groups.setdefault(cat, []).append((e, rec))
    category_summary = []
    for cat, pairs in sorted(cat_groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        pairs.sort(key=lambda x: (x[0].verdict not in CORE_VERDICTS, -x[1].stars))
        category_summary.append(
            {
                "category": cat,
                "count": len(pairs),
                "top_reps": [r.repo_full_name for _, r in pairs[:3]],
            }
        )

    items = []
    for _, e, rec, chs in chosen:
        paths = e.target_paths or list(rec.code_headers.keys())[:4] or filter_signal_tree_entries(rec.root_entries, limit=4)
        items.append(
            {
                "repo": rec.repo_full_name,
                "verdict": e.verdict,
                "category": e.category,
                "subtasks": e.mapped_subtasks,
                "stars": rec.stars,
                "lang": rec.primary_lang,
                "license": rec.license_spdx or "NoLicense",
                "pushed": (rec.pushed_at or "")[:7],
                "readme_bytes": rec.readme_length,
                "channels": chs[:4],
                "paths": paths,
                "note": (e.reference_note or rec.description)[:200],
            }
        )

    return {
        "session_id": session_id,
        "goal": goal_text,
        "total_valuable": len(valuable),
        "total_core": len(core),
        "subtask_summary": subtask_summary,
        "category_summary": category_summary[:20],
        "candidates": items,
    }


@report_app.command("curator-pack")
def cmd_report_curator_pack(
    session: str = typer.Option(..., "--session", "-s", help="Session ID"),
    top: int = typer.Option(44, "--top", help="Max subtask-stratified core repos to include in curator digest"),
    output: Path = typer.Option(Path(".gh-ref/curator_pack.json"), "--output", "-o", help="Output JSON digest for Curator agent"),
    db: Path = typer.Option(DEFAULT_DB, "--db", help="Path to SQLite state DB"),
) -> None:
    """Export a subtask-stratified digest + full taxonomy summary so the Curator never starves niche domains."""

    async def _run() -> dict[str, Any]:
        async with StateStore(db) as store:
            sess = await store.get_session(session)
            if not sess:
                raise typer.BadParameter(f"Session not found: {session}")
            hits_grouped = await store.get_session_hits_grouped(session)
            evals = await store.get_evaluations(session)
            valuable_names = [e.repo_full_name for e in evals.values() if e.verdict in VALUABLE_VERDICTS]
            rmap = await store.get_cached_repos(valuable_names)
            matrix_raw = sess.get("query_matrix") or {}
            matrix = QueryMatrix.model_validate(matrix_raw) if matrix_raw.get("goal") else None
            pack = build_stratified_curator_pack(
                session_id=session,
                goal_text=sess.get("goal_text", ""),
                matrix=matrix,
                evals=evals,
                hits_grouped=hits_grouped,
                rmap=rmap,
                top=top,
            )
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(json.dumps(pack, ensure_ascii=False, indent=2), encoding="utf-8")
            return {
                "output_path": str(output.resolve()).replace("\\", "/"),
                "candidate_count": len(pack["candidates"]),
                "subtask_counts": {s["id"]: s["total_count"] for s in pack["subtask_summary"]},
            }

    _emit_json(asyncio.run(_run()))


@report_app.command("render")
def cmd_report_render(
    session: str = typer.Option(..., "--session", "-s", help="Session ID"),
    output: Path = typer.Option(Path("reference_map.md"), "--output", "-o", help="Output file path (.md or .html)"),
    fmt: str = typer.Option("auto", "--format", "-f", help="Output format: auto | md | html | both"),
    picks: Path | None = typer.Option(None, "--picks", help="Optional curated_picks.json (5-10 goal-aligned Page 1 spotlights for HTML)"),
    db: Path = typer.Option(DEFAULT_DB, "--db", help="Path to SQLite state DB"),
) -> None:
    """Render the Dual-Layer Battle Map Markdown and/or self-contained editorial HTML report."""

    async def _run() -> dict[str, Any]:
        async with StateStore(db) as store:
            sess = await store.get_session(session)
            if not sess:
                raise typer.BadParameter(f"Session not found: {session}")
            hits_grouped = await store.get_session_hits_grouped(session)
            all_names = [hl[0]["repo_full_name"] for hl in hits_grouped.values()]
            repos_map = await store.get_cached_repos(all_names)
            evals = await store.get_evaluations(session)
            conv = await store.compute_convergence(session, round_num=int(sess["round_count"]))
            checkouts = await store.get_sparse_checkouts()
            matrix_raw = sess.get("query_matrix") or {}
            matrix = QueryMatrix.model_validate(matrix_raw) if matrix_raw.get("goal") else None

            curated_doc: CuratedPicksDoc | None = None
            if picks is not None:
                if not picks.exists():
                    raise typer.BadParameter(f"Picks file not found: {picks}")
                curated_doc = CuratedPicksDoc.model_validate(json.loads(picks.read_text(encoding="utf-8")))

            mode = fmt.lower().strip()
            if mode == "auto":
                mode = "html" if output.suffix.lower() in {".html", ".htm"} else "md"
            if mode not in {"md", "html", "both"}:
                raise typer.BadParameter(f"Unsupported format: {fmt}. Choose auto, md, html, or both.")

            output.parent.mkdir(parents=True, exist_ok=True)
            written: dict[str, Any] = {}

            if mode in {"md", "both"}:
                md_path = output if output.suffix.lower() == ".md" else output.with_suffix(".md")
                md = render_battle_map_markdown(
                    session=sess,
                    matrix=matrix,
                    repos_map=repos_map,
                    hits_grouped=hits_grouped,
                    evals=evals,
                    convergence=conv,
                    checkouts=checkouts,
                )
                md_path.write_text(md, encoding="utf-8")
                written["md_path"] = str(md_path.resolve()).replace("\\", "/")
                written["md_bytes"] = len(md.encode("utf-8"))

            if mode in {"html", "both"}:
                html_path = output if output.suffix.lower() in {".html", ".htm"} else output.with_suffix(".html")
                html_doc = render_battle_map_html(
                    session=sess,
                    matrix=matrix,
                    repos_map=repos_map,
                    hits_grouped=hits_grouped,
                    evals=evals,
                    convergence=conv,
                    checkouts=checkouts,
                    curated=curated_doc,
                )
                html_path.write_text(html_doc, encoding="utf-8")
                written["html_path"] = str(html_path.resolve()).replace("\\", "/")
                written["html_bytes"] = len(html_doc.encode("utf-8"))

            primary_path = written.get("html_path") or written.get("md_path") or str(output.resolve()).replace("\\", "/")
            primary_bytes = written.get("html_bytes") or written.get("md_bytes") or 0
            return {
                "session_id": session,
                "format": mode,
                "output_path": primary_path,
                "bytes_written": primary_bytes,
                **written,
                "convergence": conv.model_dump(),
            }

    _emit_json(asyncio.run(_run()))


@report_app.command("serve")
def cmd_report_serve(
    directory: Path = typer.Option(Path("."), "--dir", "-d", help="Directory containing rendered HTML reports"),
    port: int = typer.Option(18923, "--port", "-p", help="Local HTTP port"),
    host: str = typer.Option("127.0.0.1", "--host", help="Bind host (default 127.0.0.1)"),
) -> None:
    """Serve rendered HTML reports locally with Cache-Control: no-store so edits always appear immediately."""
    import functools
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

    target_dir = directory.resolve()
    if not target_dir.exists():
        raise typer.BadParameter(f"Directory not found: {target_dir}")

    class _NoCacheHandler(SimpleHTTPRequestHandler):
        def end_headers(self) -> None:
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.send_header("Pragma", "no-cache")
            self.send_header("Expires", "0")
            super().end_headers()

    handler = functools.partial(_NoCacheHandler, directory=str(target_dir))
    server = ThreadingHTTPServer((host, port), handler)
    typer.echo(f"Serving {target_dir} at http://{host}:{port}/ (no-cache enabled)", err=False)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


@app.command("pursue")
def cmd_pursue(
    session: str = typer.Option(..., "--session", "-s", help="Session ID"),
    subtask: str | None = typer.Option(None, "--subtask", help="Optional subtask ID to focus pursuit on"),
    seeds: str | None = typer.Option(None, "--seeds", help="Comma-separated new seed repos to snowball from"),
    exhaustive: bool = typer.Option(False, "--exhaustive", help="Exhaustive deep pursuit"),
    out_dir: Path = typer.Option(Path(".gh-ref/shards"), "--out-dir", help="Shard output directory"),
    db: Path = typer.Option(DEFAULT_DB, "--db", help="Path to SQLite state DB"),
) -> None:
    """Incremental follow-up pursuit: expand new seeds/subtask while excluding already-evaluated repos."""

    async def _run() -> dict[str, Any]:
        async with StateStore(db) as store, AsyncAPIClient() as client:
            sess = await store.get_session(session)
            if not sess:
                raise typer.BadParameter(f"Session not found: {session}")
            next_round = await store.increment_round(session)
            evals = await store.get_evaluations(session)

            seed_names: list[str] = []
            if seeds:
                for s in seeds.split(","):
                    norm = normalize_repo_name(s)
                    if norm:
                        seed_names.append(norm)
            elif subtask:
                seed_names = [
                    e.repo_full_name
                    for e in evals.values()
                    if subtask in e.mapped_subtasks and e.verdict in VALUABLE_VERDICTS
                ]
            else:
                seed_names = [
                    e.repo_full_name for e in evals.values() if e.verdict in VALUABLE_VERDICTS
                ]

            sb_stats: dict[str, Any] = {}
            if seed_names:
                await _profile_missing_repos(client, store, seed_names)
                seed_map = await store.get_cached_repos(seed_names)
                seed_recs = [seed_map[s.lower()] for s in seed_names if s.lower() in seed_map]
                hits, sb_stats = await run_snowball_expansion(
                    client, store, session, seed_recs, exhaustive=exhaustive
                )
                await store.add_hits(session, hits, round_num=next_round)
                await _profile_missing_repos(client, store, [h.repo_full_name for h in hits])

            # Immediately export ONLY unreviewed new cards (excluding already-evaluated repos!)
            hits_grouped = await store.get_session_hits_grouped(session)
            all_names = [hl[0]["repo_full_name"] for hl in hits_grouped.values()]
            repos_map = await store.get_cached_repos(all_names)
            cards, dropped = build_fingerprint_cards(
                hits_grouped, repos_map, already_evaluated=set(evals.keys()), include_evaluated=False
            )
            head, shards = partition_head_and_tail_shards(cards)
            session_dir = out_dir / f"{session}_r{next_round}"
            session_dir.mkdir(parents=True, exist_ok=True)
            head_path = session_dir / "head.txt"
            head_path.write_text("\n\n".join(c.to_compact_text() for c in head), encoding="utf-8")
            shard_paths: list[str] = []
            for idx, sh in enumerate(shards, start=1):
                sp = session_dir / f"tail_shard_{idx:02d}.txt"
                sp.write_text("\n\n".join(c.to_compact_text() for c in sh), encoding="utf-8")
                shard_paths.append(str(sp).replace("\\", "/"))

            return {
                "session_id": session,
                "round_num": next_round,
                "subtask_focus": subtask,
                "excluded_already_evaluated": len(evals),
                "snowball_stats": sb_stats,
                "new_unreviewed_candidates": len(cards),
                "head_file": str(head_path).replace("\\", "/"),
                "tail_shard_files": shard_paths,
            }

    _emit_json(asyncio.run(_run()))


@app.command("mcp")
def cmd_mcp() -> None:
    """Run the thin optional FastMCP stdio server wrapping gh-ref."""
    from gh_ref.mcp_server import run_mcp_server

    run_mcp_server()
