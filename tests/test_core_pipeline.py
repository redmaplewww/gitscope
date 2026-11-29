"""Core unit tests covering URL normalization, manifest parsing, junk gate, RRF sharding, SQLite, snowball parsing, convergence, inspector, sparse guard, and report rendering."""

from __future__ import annotations

import pytest

from gh_ref.db import StateStore
from gh_ref.http_client import extract_github_repos, normalize_repo_name
from gh_ref.inspector.deep_tree import locate_hot_subdirectories
from gh_ref.inspector.sparse_git import _validate_sparse_paths
from gh_ref.models import EvaluationRecord, QueryMatrix, RecallHit, RepoRecord, SubtaskSpec
from gh_ref.profiler.fingerprint_card import build_fingerprint_cards, partition_head_and_tail_shards
from gh_ref.profiler.junk_gate import apply_junk_gate_and_badges
from gh_ref.report import render_battle_map_markdown
from gh_ref.snowball.convergence import harvest_unfamiliar_terms
from gh_ref.snowball.readme_links import parse_readme_snowball_links
from gh_ref.workspace import parse_manifest_dependencies, scan_workspace


def test_github_url_extraction_and_reserved_filtering() -> None:
    text = """
    Check out https://github.com/VikParuchuri/marker.git and
    https://github.com/WyattBlue/auto-editor/issues/123!
    Ignore https://github.com/topics/pdf and https://github.com/features/actions
    and https://github.com/settings/tokens and https://github.com/owner/stars.
    Also see github.com/lagrassa/unsilence, awesome tool!
    """
    repos = extract_github_repos(text)
    assert repos == [
        "VikParuchuri/marker",
        "WyattBlue/auto-editor",
        "lagrassa/unsilence",
    ]
    assert normalize_repo_name("topics/python") is None
    assert normalize_repo_name("valid-user/valid.repo.git") == "valid-user/valid.repo"


def test_manifest_dependency_parsing() -> None:
    py_deps = parse_manifest_dependencies(
        "pyproject.toml",
        'dependencies = ["faster-whisper>=1.0", "silero-vad", "ffmpeg-python==0.2"]\n',
    )
    assert "faster-whisper" in py_deps
    assert "silero-vad" in py_deps

    js_deps = parse_manifest_dependencies(
        "package.json",
        '{"dependencies": {"chokidar": "^3.5.0", "@lancedb/lancedb": "^0.4.0"}}',
    )
    assert "chokidar" in js_deps
    assert "@lancedb/lancedb" in js_deps

    rs_deps = parse_manifest_dependencies(
        "Cargo.toml",
        "[dependencies]\nnotify-debouncer-full = \"0.3\"\ntree-sitter = \"0.22\"\n",
    )
    assert "notify-debouncer-full" in rs_deps
    assert "tree-sitter" in rs_deps

    go_deps = parse_manifest_dependencies(
        "go.mod",
        "require (\n\tgithub.com/fsnotify/fsnotify v1.7.0\n)\n",
    )
    assert "github.com/fsnotify/fsnotify" in go_deps


def test_junk_gate_preserves_zero_star_old_unlicensed_and_drops_shell_malware() -> None:
    # 1) 0-star, archived, old, unlicensed, zero-README real algorithm PoC -> MUST BE KEPT with badges!
    gem = RepoRecord(
        repo_full_name="phd/obscure-solver",
        stars=0,
        archived=True,
        pushed_at="2020-04-01T00:00:00Z",
        license_spdx=None,
        primary_lang="Python",
        languages={"Python": 4500},
        root_entries=["solver.py"],
        code_file_count=1,
        total_size_kb=12,
        readme_length=0,
    )
    gem = apply_junk_gate_and_badges(gem)
    assert gem.junk_status == "ok"
    badge_str = " ".join(gem.risk_badges)
    assert "0星" in badge_str
    assert "已归档" in badge_str
    assert "停更" in badge_str
    assert "无开源协议" in badge_str
    assert "无README" in badge_str

    # 2) Empty shell with only README and 0 code -> MUST BE DROPPED
    shell = RepoRecord(
        repo_full_name="spam/ppt-only",
        stars=50,
        root_entries=["README.md", "LICENSE"],
        code_file_count=0,
        total_size_kb=5,
        readme_length=1200,
    )
    shell = apply_junk_gate_and_badges(shell)
    assert shell.junk_status == "empty_shell"

    # 3) Suspected malware dropper -> MUST BE DROPPED
    mal = RepoRecord(
        repo_full_name="bad/free-tool",
        readme_excerpt="Download the crack loader from mega.nz/file.zip. Password: 1234. Disable Windows Defender.",
        code_file_count=0,
        total_size_kb=10,
    )
    mal = apply_junk_gate_and_badges(mal)
    assert mal.junk_status == "suspected_malware"


def test_rrf_cross_channel_resonance_and_sharding() -> None:
    hits_grouped = {
        "a/multi-hit": [
            {"repo_full_name": "a/multi-hit", "channel": "hn_story", "query_or_seed": "q1", "rank": 5, "subtask_ids": ["st1"]},
            {"repo_full_name": "a/multi-hit", "channel": "grep_app_code", "query_or_seed": "fp1", "rank": 3, "subtask_ids": ["st1"]},
            {"repo_full_name": "a/multi-hit", "channel": "pkg_crates", "query_or_seed": "q1", "rank": 4, "subtask_ids": []},
        ],
        "b/single-hit": [
            {"repo_full_name": "b/single-hit", "channel": "gh_repo_direct", "query_or_seed": "q1", "rank": 1, "subtask_ids": []},
        ],
        "c/empty-shell": [
            {"repo_full_name": "c/empty-shell", "channel": "gh_repo_direct", "query_or_seed": "q1", "rank": 1, "subtask_ids": []},
        ],
    }
    repos_map = {
        "a/multi-hit": RepoRecord(repo_full_name="a/multi-hit", stars=12, description="Hidden gem"),
        "b/single-hit": RepoRecord(repo_full_name="b/single-hit", stars=500, description="Popular direct"),
        "c/empty-shell": RepoRecord(repo_full_name="c/empty-shell", junk_status="empty_shell"),
    }
    cards, dropped = build_fingerprint_cards(hits_grouped, repos_map)
    assert len(dropped) == 1
    assert dropped[0].repo_full_name == "c/empty-shell"
    assert len(cards) == 2
    # Multi-channel resonant hidden gem ranks above single-channel repo
    assert cards[0].repo_full_name == "a/multi-hit"
    assert cards[0].channel_count == 3
    assert "[1] a/multi-hit" in cards[0].to_compact_text()

    head, shards = partition_head_and_tail_shards(cards, head_size=1, shard_size=1)
    assert len(head) == 1
    assert len(shards) == 1 and len(shards[0]) == 1


def test_readme_snowball_prioritizes_related_section() -> None:
    readme = """
# MyProject
Uses https://github.com/org/random-badge-tool for CI.

## Related Projects & Alternatives
- Inspired by https://github.com/alice/codename-alpha
- Compared against https://github.com/bob/codename-beta
"""
    hits = parse_readme_snowball_links("me/myproject", readme)
    related = [h for h in hits if h.channel == "snowball_readme_related"]
    assert [h.repo_full_name for h in related] == ["alice/codename-alpha", "bob/codename-beta"]


def test_terminology_harvester_surfaces_unfamiliar_jargon() -> None:
    matrix = QueryMatrix(goal="workflow retry engine", direct_queries=["workflow retry"])
    repos = [
        RepoRecord(
            repo_full_name="a/r1",
            topics=["durable-execution", "python", "state-machine"],
            manifest_deps=["temporalio", "pydantic"],
            description="Deterministic replay engine",
        ),
        RepoRecord(
            repo_full_name="b/r2",
            topics=["durable-execution", "event-sourcing"],
            manifest_deps=["temporalio", "sqlite-vec"],
            description="Durable execution with deterministic replay",
        ),
    ]
    harvest = harvest_unfamiliar_terms(repos, matrix=matrix)
    topic_names = [t for t, _ in harvest.new_topics]
    dep_names = [d for d, _ in harvest.new_deps]
    assert "durable-execution" in topic_names
    assert "python" not in topic_names
    assert "temporalio" in dep_names
    assert "pydantic" not in dep_names


def test_hot_subdir_locator_and_sparse_path_guard() -> None:
    paths = [
        "packages/ui/src/App.tsx",
        "packages/watcher/src/debounce.rs",
        "packages/watcher/src/fs_events.rs",
        "packages/watcher/src/hash_index.rs",
        "tests/watcher_test.rs",
    ]
    hot = locate_hot_subdirectories(paths, keywords=["watcher", "debounce", "hash"])
    assert hot[0]["dir"] == "packages/watcher/src"

    assert _validate_sparse_paths(["packages/watcher/src/"]) == ["packages/watcher/src"]
    with pytest.raises(ValueError):
        _validate_sparse_paths(["../escape"])


@pytest.mark.asyncio
async def test_sqlite_state_convergence_and_battle_map_render(tmp_path) -> None:
    db_path = tmp_path / "state.db"
    matrix = QueryMatrix(
        goal="Local multimodal image organizer",
        direct_queries=["local ai photo manager"],
        subtasks=[
            SubtaskSpec(id="st1", name="Incremental File Watcher", queries=["fsnotify debounce"]),
            SubtaskSpec(id="st2", name="On-device CLIP Embedding", queries=["open_clip local"]),
        ],
    )
    async with StateStore(db_path) as store:
        sid = await store.create_session(matrix.goal)
        await store.update_session_matrix(sid, matrix.model_dump(), round_num=1)

        repos = [
            RepoRecord(
                repo_full_name="peer/eagle-oss",
                stars=1200,
                license_spdx="MIT",
                primary_lang="TypeScript",
                description="Open-source local media asset manager",
            ),
            RepoRecord(
                repo_full_name="bio/genome-watch",
                stars=4,
                license_spdx=None,
                primary_lang="Rust",
                description="High-throughput genomic directory watcher",
                risk_badges=["[⚠️无开源协议·仅限借鉴思路]"],
            ),
        ]
        await store.upsert_repos(repos)
        await store.add_hits(
            sid,
            [
                RecallHit(repo_full_name="peer/eagle-oss", channel="hn_story", query_or_seed="q1", rank=1),
                RecallHit(repo_full_name="bio/genome-watch", channel="grep_app_code", query_or_seed="notify", rank=2, subtask_ids=["st1"]),
            ],
            round_num=1,
        )
        await store.save_evaluations(
            sid,
            [
                EvaluationRecord(
                    repo_full_name="peer/eagle-oss",
                    verdict="direct_peer",
                    reference_note="Overall desktop UX & local index layout",
                    is_seed=True,
                    round_num=1,
                ),
                EvaluationRecord(
                    repo_full_name="bio/genome-watch",
                    verdict="cross_domain_ref",
                    mapped_subtasks=["st1"],
                    target_paths=["crates/watcher/src"],
                    why_hard_to_find="Bioinformatics naming, caught via Rust notify dependency fingerprint",
                    reference_note="Double-buffered hash dedup state machine",
                    round_num=1,
                ),
            ],
        )

        # Round 1 is never converged yet
        c1 = await store.compute_convergence(sid, round_num=1)
        assert not c1.converged

        # Round 2 with 0 new valuable repos -> marginal gain 0% < 5% -> converged!
        r2 = await store.increment_round(sid)
        assert r2 == 2
        c2 = await store.compute_convergence(sid, round_num=2)
        assert c2.converged is True
        assert c2.marginal_gain == 0.0

        sess = await store.get_session(sid)
        assert sess is not None
        hits_grouped = await store.get_session_hits_grouped(sid)
        repos_map = await store.get_cached_repos(["peer/eagle-oss", "bio/genome-watch"])
        evals = await store.get_evaluations(sid)
        md = render_battle_map_markdown(sess, matrix, repos_map, hits_grouped, evals, c2, {})
        assert "## 一、 🎯 全貌直接对标池" in md
        assert "peer/eagle-oss" in md
        assert "### 子任务 `st1`：Incremental File Watcher" in md
        assert "bio/genome-watch" in md
        assert "crates/watcher/src" in md
        assert "无开源协议" in md


def test_workspace_scanner_never_locks_language(tmp_path) -> None:
    (tmp_path / "README.md").write_text("# Demo\nBuild a fast video cutter.", encoding="utf-8")
    (tmp_path / "requirements.txt").write_text("faster-whisper>=1.0\n", encoding="utf-8")
    digest = scan_workspace(tmp_path)
    assert digest["language_lock"] is False
    assert "README.md" in digest["docs"]
    assert "faster-whisper" in digest["manifests"]["requirements.txt"]
