"""Regression tests specifically verifying the 6 audit fixes."""

from __future__ import annotations

import json

import pytest
from typer.testing import CliRunner

from gh_ref.channels.code_fingerprint import build_github_code_query, build_sourcegraph_query
from gh_ref.channels.pkg_registries import _passes_pkg_relevance
from gh_ref.cli import app
from gh_ref.db import StateStore
from gh_ref.models import EvaluationRecord, QueryMatrix, RecallHit, RepoRecord, SubtaskSpec
from gh_ref.profiler.fingerprint_card import compute_rrf_score
from gh_ref.report import render_battle_map_markdown


def test_sourcegraph_and_gh_code_query_builders() -> None:
    sg1 = build_sourcegraph_query("SKILL.md writing style", limit=20)
    assert "repo:^github" not in sg1
    assert "file:SKILL.md" in sg1
    assert '"writing style"' in sg1

    sg2 = build_sourcegraph_query("faster-whisper silero-vad", limit=15)
    assert '"faster-whisper"' in sg2 and '"silero-vad"' in sg2

    gh1 = build_github_code_query("SKILL.md writing-style")
    assert gh1 == "filename:SKILL.md writing-style"


def test_pkg_relevance_gate_blocks_unrelated_popular_packages() -> None:
    assert not _passes_pkg_relevance("writing style analyzer", "redux-thunk", "Thunk middleware for Redux", ["redux"])
    assert not _passes_pkg_relevance("writing style analyzer", "s7cmd", "Fast command-line tool for Amazon S3", ["aws"])
    assert _passes_pkg_relevance("writing style analyzer", "humanizer-lint", "Prose writing linter and stylometry", ["writing"])
    assert _passes_pkg_relevance("stylometry", "stylometry-cli", "Burrows Delta authorship verification", ["stylometry"])


def test_orthogonal_family_rrf_prevents_single_family_inflation() -> None:
    # Noisy repo hit 3 times inside ONE family (pkg_npm) or double-counted issue channels
    noisy_hits = [
        {"channel": "gh_issues", "rank": 1, "query_or_seed": "q1", "subtask_ids": []},
        {"channel": "gh_issues_mention", "rank": 1, "query_or_seed": "q1", "subtask_ids": []},
    ]
    # Genuine repo confirmed by TWO truly orthogonal families (gh_repo + code_fingerprint)
    resonant_hits = [
        {"channel": "gh_repo_subtask", "rank": 3, "query_or_seed": "q1", "subtask_ids": []},
        {"channel": "sourcegraph_code", "rank": 3, "query_or_seed": "fp1", "subtask_ids": []},
    ]
    s_noisy, _, _, _ = compute_rrf_score(noisy_hits)
    s_resonant, _, _, _ = compute_rrf_score(resonant_hits)
    assert s_resonant > s_noisy


def test_lossless_merge_shards_cli_and_backup_ledger_render(tmp_path) -> None:
    db_path = tmp_path / "state.db"
    eval_dir = tmp_path / "evals"
    eval_dir.mkdir()

    # Seed session & 3 repos in SQLite
    async def _seed() -> None:
        async with StateStore(db_path) as store:
            await store.create_session("Writing style distillation skill", session_id="s_merge")
            matrix = QueryMatrix(
                goal="Writing style distillation skill",
                subtasks=[SubtaskSpec(id="st1", name="Style Distillation")],
            )
            await store.update_session_matrix("s_merge", matrix.model_dump(), round_num=1)
            await store.upsert_repos(
                [
                    RepoRecord(repo_full_name="a/core-skill", stars=10, primary_lang="Python", description="Core"),
                    RepoRecord(repo_full_name="b/backup-skill", stars=2, primary_lang="Python", description="Backup"),
                    RepoRecord(repo_full_name="c/noise-repo", stars=999, primary_lang="JS", description="Noise"),
                ]
            )
            await store.add_hits(
                "s_merge",
                [
                    RecallHit(repo_full_name="a/core-skill", channel="gh_repo_direct", query_or_seed="q", rank=1),
                    RecallHit(repo_full_name="b/backup-skill", channel="sourcegraph_code", query_or_seed="fp", rank=2),
                    RecallHit(repo_full_name="c/noise-repo", channel="pkg_npm", query_or_seed="q", rank=3),
                ],
                round_num=1,
            )

    import asyncio

    asyncio.run(_seed())

    # Write separate Head + Subagent shard verdict files (with intentional overlap to test priority merge)
    (eval_dir / "head.json").write_text(
        json.dumps(
            [
                {
                    "repo_full_name": "a/core-skill",
                    "verdict": "direct_peer",
                    "mapped_subtasks": ["st1"],
                    "reference_note": "Full distillation + blind eval",
                    "is_seed": True,
                }
            ]
        ),
        encoding="utf-8",
    )
    (eval_dir / "shard_01.json").write_text(
        json.dumps(
            [
                {
                    "repo_full_name": "a/core-skill",
                    "verdict": "qualified_backup",  # lower priority -> must NOT downgrade direct_peer!
                    "mapped_subtasks": ["st1"],
                },
                {
                    "repo_full_name": "b/backup-skill",
                    "verdict": "qualified_backup",
                    "mapped_subtasks": ["st1"],
                    "reference_note": "Secondary valid style skill preserved without loss",
                },
            ]
        ),
        encoding="utf-8",
    )

    runner = CliRunner()
    res = runner.invoke(
        app,
        [
            "candidates",
            "merge-shards",
            "--session",
            "s_merge",
            "--input",
            str(eval_dir),
            "--round",
            "1",
            "--db",
            str(db_path),
        ],
    )
    assert res.exit_code == 0, res.output
    payload = json.loads(res.output)
    assert payload["qualified_preserved"] == 2
    assert payload["unlisted_marked_irrelevant"] == 1

    out_md = tmp_path / "map.md"
    res2 = runner.invoke(
        app,
        ["report", "render", "--session", "s_merge", "--output", str(out_md), "--db", str(db_path)],
    )
    assert res2.exit_code == 0, res2.output
    md = out_md.read_text(encoding="utf-8")
    assert "a/core-skill" in md
    assert "长尾合格备查台账" in md
    assert "b/backup-skill" in md
    assert "c/noise-repo" not in md


def test_rank_snowball_seeds_prioritizes_rrf_and_stars_over_alphabetical() -> None:
    from gh_ref.cli import rank_snowball_seeds
    from gh_ref.models import EvaluationRecord, RepoRecord

    evals = {
        "aa/tiny-seed": EvaluationRecord(
            repo_full_name="aa/tiny-seed", verdict="direct_peer", is_seed=True, round_num=1
        ),
        "zz/flagship-seed": EvaluationRecord(
            repo_full_name="zz/flagship-seed", verdict="direct_peer", is_seed=True, round_num=1
        ),
        "mm/high-star-seed": EvaluationRecord(
            repo_full_name="mm/high-star-seed", verdict="direct_peer", is_seed=True, round_num=1
        ),
        "bb/non-seed-peer": EvaluationRecord(
            repo_full_name="bb/non-seed-peer", verdict="direct_peer", is_seed=False, round_num=1
        ),
    }
    hits_grouped = {
        "aa/tiny-seed": [{"channel": "gh_repo_direct", "rank": 20}],
        "zz/flagship-seed": [
            {"channel": "gh_repo_direct", "rank": 1},
            {"channel": "awesome_list", "rank": 1},
            {"channel": "sourcegraph_code", "rank": 2},
        ],
        "mm/high-star-seed": [{"channel": "gh_repo_direct", "rank": 20}],
        "bb/non-seed-peer": [
            {"channel": "gh_repo_direct", "rank": 1},
            {"channel": "awesome_list", "rank": 1},
        ],
    }
    repos_map = {
        "aa/tiny-seed": RepoRecord(repo_full_name="aa/tiny-seed", stars=12),
        "zz/flagship-seed": RepoRecord(repo_full_name="zz/flagship-seed", stars=5000),
        "mm/high-star-seed": RepoRecord(repo_full_name="mm/high-star-seed", stars=3000),
        "bb/non-seed-peer": RepoRecord(repo_full_name="bb/non-seed-peer", stars=99999),
    }
    ranked = rank_snowball_seeds(evals, hits_grouped, repos_map)
    assert ranked == [
        "zz/flagship-seed",
        "mm/high-star-seed",
        "aa/tiny-seed",
        "bb/non-seed-peer",
    ]


def test_filter_signal_tree_entries_strips_boilerplate_and_keeps_code() -> None:
    from gh_ref.profiler.fingerprint_card import filter_signal_tree_entries

    raw = [
        ".gitattributes",
        ".github/{CODEOWNERS,FUNDING.yml,ISSUE_TEMPLATE,workflows}",
        ".gitignore",
        ".prettierrc.json",
        "CHANGELOG.md",
        "CONTRIBUTING.md",
        "LICENSE",
        "README.md",
        "SKILL.md",
        "agents/{openai.yaml}",
        "references/{patterns.md}",
        "scripts/{lint.py}",
        "skills/{humanizer}",
        "package-lock.json",
    ]
    kept = filter_signal_tree_entries(raw, limit=8)
    assert kept == [
        "SKILL.md",
        "agents/{openai.yaml}",
        "references/{patterns.md}",
        "scripts/{lint.py}",
        "skills/{humanizer}",
    ]


def test_partition_shards_enforces_42kb_byte_cap() -> None:
    from gh_ref.models import FingerprintCard
    from gh_ref.profiler.fingerprint_card import partition_head_and_tail_shards

    cards = [
        FingerprintCard(
            card_id=i,
            repo_full_name=f"org/repo-{i}",
            rrf_score=0.05,
            channel_count=1,
            channels=["gh_repo_direct"],
            provenance=["gh_repo_direct:writing style"],
            subtask_hints=["S1"],
            stars=100,
            pushed_at="2026-11-01",
            license_spdx="MIT",
            primary_lang="Python",
            risk_badges=[],
            description="A" * 180,
            topics=["writing", "style", "skill"],
            top_deps=["pydantic", "httpx"],
            root_entries=["SKILL.md", "src/main.py"],
            code_file_count=5,
            readme_length=2000,
        )
        for i in range(1, 160)
    ]
    head, shards = partition_head_and_tail_shards(cards, head_size=80, shard_size=80, max_shard_bytes=12000)
    assert len(head) + sum(len(s) for s in shards) == len(cards)
    for group in [head, *shards]:
        payload_bytes = len("\n\n".join(c.to_compact_text() for c in group).encode("utf-8"))
        assert payload_bytes <= 12000


def test_html_report_render_curated_picks_xss_safe_and_curator_pack(tmp_path: Path) -> None:
    import asyncio
    from typer.testing import CliRunner
    from gh_ref.cli import app
    from gh_ref.db import StateStore
    from gh_ref.models import EvaluationRecord, QueryMatrix, RecallHit, RepoRecord, SubtaskSpec

    db_path = tmp_path / "html_test.db"

    async def _seed() -> None:
        async with StateStore(db_path) as st:
            await st.create_session("文风蒸馏 Skill 检索", session_id="s_html")
            await st.update_session_matrix(
                "s_html",
                QueryMatrix(
                    goal="文风蒸馏 Skill 检索",
                    subtasks=[SubtaskSpec(id="S1", name="个人文风蒸馏", description="从样本提取风格指南")],
                ).model_dump(),
            )
            await st.upsert_repos(
                [
                    RepoRecord(
                        repo_full_name="a/distiller",
                        stars=320,
                        license_spdx="MIT",
                        primary_lang="Python",
                        description="Safe test </script><img onerror=alert(1)> distiller",
                        root_entries=["SKILL.md", "scripts/extract.py"],
                        readme_length=1200,
                    ),
                    RepoRecord(
                        repo_full_name="b/backup-pack",
                        stars=5,
                        license_spdx=None,
                        description="Secondary backup skill",
                        root_entries=["SKILL.md"],
                        readme_length=0,
                    ),
                ]
            )
            await st.add_hits(
                "s_html",
                [
                    RecallHit(repo_full_name="a/distiller", channel="gh_repo_direct", query_or_seed="style", rank=1),
                    RecallHit(repo_full_name="b/backup-pack", channel="gh_code_fingerprint", query_or_seed="SKILL.md", rank=2),
                ],
                round_num=1,
            )
            await st.save_evaluations(
                "s_html",
                [
                    EvaluationRecord(
                        repo_full_name="a/distiller",
                        verdict="direct_peer",
                        mapped_subtasks=["S1"],
                        reference_note="核心文风蒸馏框架",
                        is_seed=True,
                        round_num=1,
                    ),
                    EvaluationRecord(
                        repo_full_name="b/backup-pack",
                        verdict="qualified_backup",
                        mapped_subtasks=["S1"],
                        reference_note="",
                        is_seed=False,
                        round_num=1,
                    ),
                ],
            )

    asyncio.run(_seed())

    runner = CliRunner()
    pack_path = tmp_path / "pack.json"
    r_pack = runner.invoke(
        app,
        ["report", "curator-pack", "--session", "s_html", "--output", str(pack_path), "--db", str(db_path)],
    )
    assert r_pack.exit_code == 0, r_pack.output
    pack = json.loads(pack_path.read_text(encoding="utf-8"))
    assert len(pack["candidates"]) == 1
    assert pack["candidates"][0]["repo"] == "a/distiller"

    picks_path = tmp_path / "picks.json"
    picks_path.write_text(
        json.dumps(
            {
                "title": "文风蒸馏选型简报",
                "strategy_note": "聚焦个人语料提取与可复用路径。",
                "picks": [
                    {
                        "repo_full_name": "a/distiller",
                        "slot_label": "主干框架",
                        "fit_reason": "直接覆盖样本提取到风格规则生成。",
                        "takeaway_paths": ["SKILL.md", "scripts/extract.py"],
                        "caveat": "需自行补充中文标点规则。",
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    out_html = tmp_path / "brief.html"
    r_html = runner.invoke(
        app,
        [
            "report",
            "render",
            "--session",
            "s_html",
            "--picks",
            str(picks_path),
            "--output",
            str(out_html),
            "--db",
            str(db_path),
        ],
    )
    assert r_html.exit_code == 0, r_html.output
    html_text = out_html.read_text(encoding="utf-8")
    assert "<!doctype html>" in html_text.lower()
    assert "a/distiller" in html_text
    assert "b/backup-pack" in html_text
    # Ensure </script> inside repo description is safely escaped so script tag cannot break
    assert "</script><img" not in html_text
    assert "\\u003c/script\\u003e" in html_text
    # Ensure zero external CDN dependencies
    assert "https://cdn." not in html_text
    assert "gstatic.com" not in html_text


def test_subtask_direct_queries_alias_and_stratified_curator_and_seeds(tmp_path: Path) -> None:
    import asyncio
    from gh_ref.cli import build_stratified_curator_pack, rank_snowball_seeds
    from gh_ref.db import StateStore
    from gh_ref.models import (
        ConvergenceMetrics,
        CuratedPick,
        CuratedPicksDoc,
        EvaluationRecord,
        LandscapeLayer,
        QueryMatrix,
        RecallHit,
        RepoRecord,
        SubtaskSpec,
    )
    from gh_ref.report_html import render_battle_map_html

    # 1. SubtaskSpec accepts `direct_queries` alias without dropping queries
    st1 = SubtaskSpec.model_validate(
        {"id": "S1", "name": "宏观 CFD", "direct_queries": ["openfoam agent", "cfd llm"]}
    )
    assert st1.queries == ["openfoam agent", "cfd llm"]

    # 2. Seed ranking round-robins across S1 & S2 so S2 isn't starved by higher-star S1
    evals: dict[str, EvaluationRecord] = {}
    hits: dict[str, list[dict]] = {}
    rmap: dict[str, RepoRecord] = {}
    for i in range(1, 15):
        name = f"cfd/repo-{i}"
        evals[name] = EvaluationRecord(
            repo_full_name=name,
            verdict="direct_peer",
            category="CFD/OpenFOAM",
            mapped_subtasks=["S1"],
            is_seed=True,
        )
        hits[name] = [{"channel": "gh_repo_direct", "rank": i}, {"channel": "awesome_list", "rank": i}]
        rmap[name] = RepoRecord(repo_full_name=name, stars=5000 - i * 100)
    for i in range(1, 8):
        name = f"md/repo-{i}"
        evals[name] = EvaluationRecord(
            repo_full_name=name,
            verdict="direct_peer",
            category="分子动力学/LAMMPS",
            mapped_subtasks=["S2"],
            is_seed=True,
        )
        hits[name] = [{"channel": "gh_repo_direct", "rank": 5 + i}]
        rmap[name] = RepoRecord(repo_full_name=name, stars=200 - i * 10)

    seeds = rank_snowball_seeds(evals, hits, rmap, subtask_ids=["S1", "S2"])
    # First 4 seeds must interleave S1 and S2 fairly
    assert seeds[0].startswith("cfd/")
    assert seeds[1].startswith("md/")
    assert any(s.startswith("md/") for s in seeds[:4])

    # 3. Stratified curator-pack guarantees S2 gets strong quota despite lower stars than S1
    matrix = QueryMatrix(
        goal="AI4S 自动仿真",
        subtasks=[
            SubtaskSpec(id="S1", name="宏观 CFD"),
            SubtaskSpec(id="S2", name="微观 MD/DFT"),
        ],
    )
    pack = build_stratified_curator_pack("s_strat", "AI4S 自动仿真", matrix, evals, hits, rmap, top=16)
    s2_in_pack = [c for c in pack["candidates"] if "S2" in c["subtasks"]]
    assert len(s2_in_pack) >= 5
    assert {c["category"] for c in pack["category_summary"]} == {"CFD/OpenFOAM", "分子动力学/LAMMPS"}

    # 4. Category persists cleanly in SQLite and renders in HTML Page 1 landscape_layers + category filter
    db_path = tmp_path / "cat.db"

    async def _persist() -> dict[str, EvaluationRecord]:
        async with StateStore(db_path) as st:
            await st.create_session("AI4S", session_id="s_cat")
            await st.save_evaluations("s_cat", [evals["md/repo-1"]])
            return await st.get_evaluations("s_cat")

    loaded = asyncio.run(_persist())
    assert loaded["md/repo-1"].category == "分子动力学/LAMMPS"

    html_doc = render_battle_map_html(
        session={"session_id": "s_strat", "goal_text": "AI4S 自动仿真", "round_count": 2},
        matrix=matrix,
        repos_map=rmap,
        hits_grouped=hits,
        evals=evals,
        convergence=ConvergenceMetrics(round_num=2, new_valuable_count=1, total_valuable_count=21, marginal_gain=0.04, converged=True, reason="ok"),
        checkouts={},
        curated=CuratedPicksDoc(
            title="AI4S 分层简报",
            strategy_note="宏观与微观并重。",
            landscape_layers=[
                LandscapeLayer(
                    layer_name="微观 MD/DFT",
                    repo_count=7,
                    summary="覆盖 LAMMPS 与 VASP。",
                    representatives=["md/repo-1"],
                    filter_subtask="S2",
                    filter_category="分子动力学/LAMMPS",
                )
            ],
            picks=[
                CuratedPick(
                    repo_full_name="md/repo-1",
                    slot_label="微观主力",
                    fit_reason="覆盖分子动力学自动建模。",
                    takeaway_paths=["README.md"],
                    caveat="需自行配置集群环境。",
                )
            ],
        ),
    )
    assert "全局分层汇总" in html_doc
    assert "分子动力学/LAMMPS" in html_doc
    assert "ledger-cat" in html_doc


def test_multi_lens_curated_recommendations_and_consensus() -> None:
    from gh_ref.models import (
        ConvergenceMetrics,
        CuratedPick,
        CuratedPicksDoc,
        EvaluationRecord,
        PickLens,
        QueryMatrix,
        RepoRecord,
        SubtaskSpec,
    )
    from gh_ref.report_html import build_report_payload, render_battle_map_html

    matrix = QueryMatrix(
        goal="AI4S 多维度选型",
        subtasks=[
            SubtaskSpec(id="S1", name="宏观仿真"),
            SubtaskSpec(id="S2", name="微观仿真"),
            SubtaskSpec(id="S3", name="通用工具与评测"),
        ],
    )

    specs = [
        # (name, stars, lic, pushed, readme_len, archived, verdict, cat, subtasks, channels, is_seed, paths)
        ("lab/cfd-mature", 4200, "MIT", "2026-03-10", 5000, False, "direct_peer", "CFD仿真", ["S1"], ["gh_repo_direct", "gh_code_fingerprint"], True, ["src/agent.py", "cases/"]),
        ("lab/md-mature", 1800, "Apache-2.0", "2026-02-20", 4000, False, "direct_peer", "分子动力学", ["S2"], ["gh_repo_direct", "gh_readme_awesome"], True, ["md/runner.py", "examples/"]),
        ("lab/dft-lib", 6500, "MIT", "2026-04-01", 8000, False, "library_block", "量子化学", ["S2"], ["gh_repo_direct"], False, ["core/vasp.py", "io/"]),
        ("lab/bench-suite", 900, "BSD-3-Clause", "2026-04-02", 3200, False, "submodule_ref", "仿真评测", ["S3"], ["gh_repo_direct", "snowball_readme"], False, ["benchmarks/", "eval.py"]),
        ("gem/md-agent-zero", 18, "MIT", "2026-04-05", 1500, False, "direct_peer", "分子动力学", ["S2"], ["snowball_readme", "gh_code_fingerprint", "gh_repo_direct"], True, ["lammps_mcp.py", "prompts/"]),
        ("gem/cfd-hidden", 42, "Apache-2.0", "2026-03-28", 1200, False, "submodule_ref", "CFD仿真", ["S1"], ["snowball_contributors", "gh_repo_direct"], False, ["foam_tools/", "mesh.py"]),
        ("gem/cad-bridge", 65, "MIT", "2026-04-04", 2100, False, "cross_domain_ref", "前处理MCP", ["S3"], ["snowball_forks", "gh_code_fingerprint"], False, ["mcp_server.py", "cad/"]),
        ("gem/dft-skill", 12, "MIT", "2026-04-06", 900, False, "submodule_ref", "量子化学", ["S2"], ["snowball_readme", "gh_code_fingerprint"], False, ["SKILL.md", "scripts/"]),
        ("old/archived-giant", 9500, "MIT", "2021-01-01", 9000, True, "direct_peer", "CFD仿真", ["S1"], ["gh_repo_direct"], False, ["src/"]),
        ("nol/unlicensed-tiny", 350, None, "2025-11-01", 80, False, "direct_peer", "CFD仿真", ["S1"], ["gh_repo_direct"], False, ["main.py"]),
    ]

    rmap: dict[str, RepoRecord] = {}
    hits: dict[str, list[dict[str, object]]] = {}
    evals: dict[str, EvaluationRecord] = {}
    for name, stars, lic, pushed, rlen, arch, verdict, cat, subs, chs, is_seed, paths in specs:
        rl = name.lower()
        rmap[rl] = RepoRecord(
            repo_full_name=name,
            stars=stars,
            license_spdx=lic,
            pushed_at=pushed,
            readme_length=rlen,
            archived=arch,
            primary_lang="Python",
            description=f"{cat} demo repo {name}",
            root_entries=paths,
        )
        hits[rl] = [{"channel": ch, "rank": 1, "query_or_seed": "q"} for ch in chs]
        evals[rl] = EvaluationRecord(
            repo_full_name=name,
            verdict=verdict,
            category=cat,
            mapped_subtasks=subs,
            target_paths=paths,
            reference_note=f"{cat} 核心参考实现",
            is_seed=is_seed,
            round_num=2,
        )

    curated = CuratedPicksDoc(
        title="AI4S 多维度精选测试",
        strategy_note="测试多算法视角。",
        picks=[
            CuratedPick(repo_full_name="lab/cfd-mature", slot_label="宏观主力", fit_reason="成熟 CFD Agent", takeaway_paths=["src/agent.py"], caveat="依赖 OpenFOAM"),
            CuratedPick(repo_full_name="gem/md-agent-zero", slot_label="微观黑马", fit_reason="LAMMPS 自动仿真", takeaway_paths=["lammps_mcp.py"], caveat="社区早期"),
        ],
        extra_lenses=[
            PickLens(
                id="micro_only",
                label="微观专项",
                algorithm_tag="LLM 微观定制",
                rationale="仅聚焦分子动力学与量子化学。",
                picks=[
                    CuratedPick(repo_full_name="gem/md-agent-zero", slot_label="MD 专项", fit_reason="直连 LAMMPS", takeaway_paths=["lammps_mcp.py"], caveat="小众仓"),
                    CuratedPick(repo_full_name="gem/dft-skill", slot_label="DFT 技能", fit_reason="VASP/QE 技能包", takeaway_paths=["SKILL.md"], caveat="偏科研脚本"),
                ],
            )
        ],
    )

    conv = ConvergenceMetrics(round_num=2, new_valuable_count=1, total_valuable_count=10, marginal_gain=0.04, converged=True, reason="ok")
    payload = build_report_payload(
        session={"session_id": "s_lens", "goal_text": "AI4S", "round_count": 2},
        matrix=matrix,
        repos_map=rmap,
        hits_grouped=hits,
        evals=evals,
        convergence=conv,
        checkouts={},
        curated=curated,
    )

    lens_map = {ly["id"]: ly for ly in payload["pick_lenses"]}
    assert set(lens_map.keys()) == {"goal", "production", "gems", "recent", "modular", "micro_only"}

    # Production lens must exclude archived giant and unlicensed tiny README repo
    prod_repos = {p["repo"] for p in lens_map["production"]["picks"]}
    assert "old/archived-giant" not in prod_repos
    assert "nol/unlicensed-tiny" not in prod_repos
    assert "lab/cfd-mature" in prod_repos

    # Hidden gems lens must focus on <150 star non-archived repos
    gem_repos = [p["repo"] for p in lens_map["gems"]["picks"]]
    assert all(rmap[r.lower()].stars < 150 for r in gem_repos)
    assert "gem/md-agent-zero" in gem_repos
    assert "lab/cfd-mature" not in gem_repos

    # Modular lens must prioritize submodule/cross-domain/library roles
    mod_verdicts = {p["verdict"] for p in lens_map["modular"]["picks"]}
    assert mod_verdicts.issubset({"submodule_ref", "cross_domain_ref", "library_block"})
    assert "gem/cad-bridge" in {p["repo"] for p in lens_map["modular"]["picks"]}

    # Cross-lens consensus must mark repos surfaced by multiple lenses
    md_goal_pick = next(p for p in lens_map["goal"]["picks"] if p["repo"] == "gem/md-agent-zero")
    assert len(md_goal_pick["matched_lenses"]) >= 3
    assert payload["unique_curated_count"] >= 6

    html_doc = render_battle_map_html(
        session={"session_id": "s_lens", "goal_text": "AI4S", "round_count": 2},
        matrix=matrix,
        repos_map=rmap,
        hits_grouped=hits,
        evals=evals,
        convergence=conv,
        checkouts={},
        curated=curated,
    )
    assert "多维度精选推荐" in html_doc
    assert "lens-btn" in html_doc
    assert "lens-meta-bar" in html_doc
    assert "冷门黑马" in html_doc
    assert "微观专项" in html_doc
