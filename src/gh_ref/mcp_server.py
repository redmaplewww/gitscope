"""Thin optional FastMCP stdio wrapper around the gh-ref core engine."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from gh_ref.auth import TokenPool
from gh_ref.channels import run_all_channels
from gh_ref.channels.community_links import ingest_text_as_hits
from gh_ref.db import VALUABLE_VERDICTS, StateStore
from gh_ref.http_client import AsyncAPIClient, normalize_repo_name
from gh_ref.inspector.deep_tree import deep_inspect_repo
from gh_ref.inspector.sparse_git import sparse_checkout_repo
from gh_ref.models import EvaluationRecord, QueryMatrix, RepoRecord
from gh_ref.profiler.fingerprint_card import (
    build_fingerprint_cards,
    partition_head_and_tail_shards,
)
from gh_ref.profiler.graphql_batch import profile_repos_batch
from gh_ref.report import render_battle_map_markdown
from gh_ref.snowball import run_snowball_expansion
from gh_ref.snowball.convergence import harvest_unfamiliar_terms
from gh_ref.workspace import scan_workspace

mcp = FastMCP("gh-ref")
DEFAULT_DB = ".gh-ref/state.db"


@mcp.tool()
async def gh_ref_status() -> str:
    """Check GitHub auth token availability and optional external search API keys."""
    return json.dumps(TokenPool().status_summary(), ensure_ascii=False, indent=2)


@mcp.tool()
async def gh_ref_context_scan(workspace: str = ".") -> str:
    """Scan local workspace docs/manifests for problem context without locking target language."""
    return json.dumps(scan_workspace(workspace), ensure_ascii=False, indent=2)


@mcp.tool()
async def gh_ref_session_init(goal: str, workspace: str = "", db_path: str = DEFAULT_DB) -> str:
    """Initialize a new retrieval session in SQLite."""
    digest = scan_workspace(workspace) if workspace else {}
    async with StateStore(db_path) as store:
        sid = await store.create_session(goal, workspace_digest=digest)
        seen = await store.get_all_seen_repos_global(exclude_session=sid)
        return json.dumps(
            {"session_id": sid, "goal": goal, "previously_seen_global_count": len(seen)},
            ensure_ascii=False,
            indent=2,
        )


@mcp.tool()
async def gh_ref_recall_run(
    session_id: str,
    query_matrix_json: str,
    exhaustive: bool = False,
    db_path: str = DEFAULT_DB,
) -> str:
    """Run all 7 heterogeneous recall channels and GraphQL-profile new candidates."""
    matrix = QueryMatrix.model_validate(json.loads(query_matrix_json))
    async with StateStore(db_path) as store, AsyncAPIClient() as client:
        sess = await store.get_session(session_id)
        if not sess:
            return json.dumps({"error": f"Session not found: {session_id}"})
        rnum = int(sess["round_count"])
        await store.update_session_matrix(session_id, matrix.model_dump(), round_num=rnum)
        hits, ch_stats = await run_all_channels(client, matrix, exhaustive=exhaustive)
        inserted = await store.add_hits(session_id, hits, round_num=rnum)
        all_repos = await store.get_session_hit_repos(session_id)
        cached = await store.get_cached_repos(all_repos)
        missing = [r for r in all_repos if r.lower() not in cached]
        if missing:
            profiled = await profile_repos_batch(client, missing)
            await store.upsert_repos(profiled)
        return json.dumps(
            {
                "session_id": session_id,
                "raw_hits": len(hits),
                "inserted": inserted,
                "total_unique_repos": len(all_repos),
                "newly_profiled": len(missing),
                "channel_stats": ch_stats,
            },
            ensure_ascii=False,
            indent=2,
        )


@mcp.tool()
async def gh_ref_ingest_text(
    session_id: str,
    text: str,
    source: str = "host_search_web",
    query_label: str = "web_search",
    db_path: str = DEFAULT_DB,
) -> str:
    """Extract GitHub repos from web search snippets/blogs and profile them."""
    hits = ingest_text_as_hits(text, source_label=source, query_label=query_label)
    async with StateStore(db_path) as store, AsyncAPIClient() as client:
        sess = await store.get_session(session_id)
        if not sess:
            return json.dumps({"error": f"Session not found: {session_id}"})
        rnum = int(sess["round_count"])
        inserted = await store.add_hits(session_id, hits, round_num=rnum)
        names = [h.repo_full_name for h in hits]
        cached = await store.get_cached_repos(names)
        missing = [r for r in names if r.lower() not in cached]
        if missing:
            await store.upsert_repos(await profile_repos_batch(client, missing))
        return json.dumps(
            {"extracted": names, "inserted": inserted, "newly_profiled": len(missing)},
            ensure_ascii=False,
            indent=2,
        )


@mcp.tool()
async def gh_ref_candidates_shard(
    session_id: str,
    head_size: int = 80,
    shard_size: int = 60,
    out_dir: str = ".gh-ref/shards",
    db_path: str = DEFAULT_DB,
) -> str:
    """Export compact Fingerprint Cards into Head Pool and Tail Shards for zero-blind-drop screening."""
    async with StateStore(db_path) as store:
        hits_grouped = await store.get_session_hits_grouped(session_id)
        all_names = [hl[0]["repo_full_name"] for hl in hits_grouped.values()]
        repos_map = await store.get_cached_repos(all_names)
        evals = await store.get_evaluations(session_id)
        cards, dropped = build_fingerprint_cards(
            hits_grouped, repos_map, already_evaluated=set(evals.keys())
        )
        head, shards = partition_head_and_tail_shards(cards, head_size=head_size, shard_size=shard_size)
        sdir = Path(out_dir) / session_id
        sdir.mkdir(parents=True, exist_ok=True)
        head_file = sdir / "head.txt"
        head_file.write_text("\n\n".join(c.to_compact_text() for c in head), encoding="utf-8")
        shard_files: list[str] = []
        for idx, sh in enumerate(shards, start=1):
            sp = sdir / f"tail_shard_{idx:02d}.txt"
            sp.write_text("\n\n".join(c.to_compact_text() for c in sh), encoding="utf-8")
            shard_files.append(str(sp).replace("\\", "/"))
        return json.dumps(
            {
                "total_unreviewed": len(cards),
                "hard_dropped_junk": len(dropped),
                "head_file": str(head_file).replace("\\", "/"),
                "tail_shard_files": shard_files,
            },
            ensure_ascii=False,
            indent=2,
        )


@mcp.tool()
async def gh_ref_candidates_mark(
    session_id: str, evaluations_json: str, db_path: str = DEFAULT_DB
) -> str:
    """Save Host/Subagent candidate evaluations and return current convergence status."""
    raw = json.loads(evaluations_json)
    if isinstance(raw, dict) and "evaluations" in raw:
        raw = raw["evaluations"]
    async with StateStore(db_path) as store:
        sess = await store.get_session(session_id)
        if not sess:
            return json.dumps({"error": f"Session not found: {session_id}"})
        rnum = int(sess["round_count"])
        records = [EvaluationRecord.model_validate({**item, "round_num": item.get("round_num", rnum)}) for item in raw]
        saved = await store.save_evaluations(session_id, records)
        conv = await store.compute_convergence(session_id, round_num=rnum)
        return json.dumps(
            {"saved": saved, "convergence": conv.model_dump()}, ensure_ascii=False, indent=2
        )


@mcp.tool()
async def gh_ref_snowball_run(
    session_id: str,
    seeds_csv: str = "",
    exhaustive: bool = False,
    db_path: str = DEFAULT_DB,
) -> str:
    """Run 2-hop graph snowballing from seeds and harvest unfamiliar terminology."""
    async with StateStore(db_path) as store, AsyncAPIClient() as client:
        sess = await store.get_session(session_id)
        if not sess:
            return json.dumps({"error": f"Session not found: {session_id}"})
        next_round = await store.increment_round(session_id)
        evals = await store.get_evaluations(session_id)
        if seeds_csv:
            seed_names = [r for r in (normalize_repo_name(x) for x in seeds_csv.split(",")) if r]
        else:
            seed_names = [
                e.repo_full_name
                for e in evals.values()
                if e.is_seed or e.verdict in {"direct_peer", "submodule_ref", "cross_domain_ref"}
            ]
        cached = await store.get_cached_repos(seed_names)
        missing_seeds = [r for r in seed_names if r.lower() not in cached]
        if missing_seeds:
            await store.upsert_repos(await profile_repos_batch(client, missing_seeds))
            cached = await store.get_cached_repos(seed_names)
        seed_recs = [cached[s.lower()] for s in seed_names if s.lower() in cached]
        hits, sb_stats = await run_snowball_expansion(
            client, store, session_id, seed_recs, exhaustive=exhaustive
        )
        inserted = await store.add_hits(session_id, hits, round_num=next_round)
        hit_names = [h.repo_full_name for h in hits]
        cached_hits = await store.get_cached_repos(hit_names)
        missing_hits = [r for r in hit_names if r.lower() not in cached_hits]
        if missing_hits:
            await store.upsert_repos(await profile_repos_batch(client, missing_hits))
        val_names = [e.repo_full_name for e in evals.values() if e.verdict in VALUABLE_VERDICTS]
        val_map = await store.get_cached_repos(val_names)
        matrix_raw = sess.get("query_matrix") or {}
        matrix = QueryMatrix.model_validate(matrix_raw) if matrix_raw.get("goal") else None
        harvest = harvest_unfamiliar_terms(list(val_map.values()), matrix=matrix)
        return json.dumps(
            {
                "round_num": next_round,
                "snowball_stats": sb_stats,
                "inserted_hits": inserted,
                "harvested_terms": harvest.model_dump(),
            },
            ensure_ascii=False,
            indent=2,
        )


@mcp.tool()
async def gh_ref_inspect_deep(
    repos_csv: str, keywords_csv: str = "", db_path: str = DEFAULT_DB
) -> str:
    """Deep-inspect repos for full code tree, hot submodules, and zero-README code headers."""
    clean = [r for r in (normalize_repo_name(x) for x in repos_csv.split(",")) if r]
    kws = [k.strip() for k in keywords_csv.split(",") if k.strip()]
    async with StateStore(db_path) as store, AsyncAPIClient() as client:
        cached = await store.get_cached_repos(clean)
        missing = [r for r in clean if r.lower() not in cached]
        if missing:
            await store.upsert_repos(await profile_repos_batch(client, missing))
            cached = await store.get_cached_repos(clean)
        results: list[dict[str, Any]] = []
        updated: list[RepoRecord] = []
        for rname in clean:
            rec = cached.get(rname.lower()) or RepoRecord(repo_full_name=rname)
            results.append(await deep_inspect_repo(client, rec, keywords=kws))
            updated.append(rec)
        await store.upsert_repos(updated)
        return json.dumps(results, ensure_ascii=False, indent=2)


@mcp.tool()
async def gh_ref_checkout_sparse(
    repo_full_name: str,
    paths_csv: str,
    dest_root: str = ".gh-ref/repos",
    db_path: str = DEFAULT_DB,
) -> str:
    """Blobless sparse checkout (`git clone --filter=blob:none`) of specific reference subdirectories."""
    paths = [p.strip() for p in paths_csv.split(",") if p.strip()]
    res = sparse_checkout_repo(repo_full_name, paths, dest_root=dest_root)
    if res.get("ok"):
        async with StateStore(db_path) as store:
            await store.record_sparse_checkout(
                res["repo_full_name"], res["local_path"], res["requested_paths"]
            )
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
async def gh_ref_report_render(
    session_id: str, output_path: str = "reference_map.md", db_path: str = DEFAULT_DB
) -> str:
    """Render the Dual-Layer Markdown Battle Map report."""
    async with StateStore(db_path) as store:
        sess = await store.get_session(session_id)
        if not sess:
            return json.dumps({"error": f"Session not found: {session_id}"})
        hits_grouped = await store.get_session_hits_grouped(session_id)
        all_names = [hl[0]["repo_full_name"] for hl in hits_grouped.values()]
        repos_map = await store.get_cached_repos(all_names)
        evals = await store.get_evaluations(session_id)
        conv = await store.compute_convergence(session_id, round_num=int(sess["round_count"]))
        checkouts = await store.get_sparse_checkouts()
        matrix_raw = sess.get("query_matrix") or {}
        matrix = QueryMatrix.model_validate(matrix_raw) if matrix_raw.get("goal") else None
        md = render_battle_map_markdown(
            sess, matrix, repos_map, hits_grouped, evals, conv, checkouts
        )
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(md, encoding="utf-8")
        return json.dumps(
            {"output_path": str(out.resolve()).replace("\\", "/"), "convergence": conv.model_dump()},
            ensure_ascii=False,
            indent=2,
        )


def run_mcp_server() -> None:
    mcp.run(transport="stdio")
