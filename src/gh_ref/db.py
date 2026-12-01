"""Async SQLite state store for incremental multi-round retrieval and repo cache."""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

import aiosqlite

from gh_ref.models import (
    ConvergenceMetrics,
    EvaluationRecord,
    RecallHit,
    RepoRecord,
    utcnow_iso,
)

SCHEMA_SQL = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS sessions (
    session_id TEXT PRIMARY KEY,
    goal_text TEXT NOT NULL,
    workspace_digest_json TEXT DEFAULT '{}',
    query_matrix_json TEXT DEFAULT '{}',
    round_count INTEGER DEFAULT 1,
    status TEXT DEFAULT 'active',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS repos (
    repo_full_name TEXT PRIMARY KEY,
    repo_lower TEXT NOT NULL UNIQUE,
    html_url TEXT DEFAULT '',
    owner TEXT DEFAULT '',
    name TEXT DEFAULT '',
    description TEXT DEFAULT '',
    stars INTEGER DEFAULT 0,
    forks INTEGER DEFAULT 0,
    archived INTEGER DEFAULT 0,
    is_fork INTEGER DEFAULT 0,
    parent_full_name TEXT,
    default_branch TEXT DEFAULT 'main',
    created_at TEXT,
    pushed_at TEXT,
    license_spdx TEXT,
    primary_lang TEXT,
    languages_json TEXT DEFAULT '{}',
    topics_json TEXT DEFAULT '[]',
    manifest_deps_json TEXT DEFAULT '[]',
    root_entries_json TEXT DEFAULT '[]',
    code_file_count INTEGER DEFAULT 0,
    total_size_kb INTEGER DEFAULT 0,
    readme_length INTEGER DEFAULT 0,
    readme_excerpt TEXT DEFAULT '',
    code_headers_json TEXT DEFAULT '{}',
    deep_tree_json TEXT DEFAULT '[]',
    junk_status TEXT DEFAULT 'ok',
    junk_reason TEXT DEFAULT '',
    risk_badges_json TEXT DEFAULT '[]',
    fetched_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS session_hits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    repo_full_name TEXT NOT NULL,
    repo_lower TEXT NOT NULL,
    round_num INTEGER DEFAULT 1,
    channel TEXT NOT NULL,
    query_or_seed TEXT NOT NULL,
    rank INTEGER DEFAULT 1,
    subtask_ids_json TEXT DEFAULT '[]',
    snippet TEXT DEFAULT '',
    extra_json TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    UNIQUE(session_id, repo_lower, channel, query_or_seed)
);

CREATE INDEX IF NOT EXISTS idx_hits_session ON session_hits(session_id, repo_lower);

CREATE TABLE IF NOT EXISTS evaluations (
    session_id TEXT NOT NULL,
    repo_full_name TEXT NOT NULL,
    repo_lower TEXT NOT NULL,
    verdict TEXT NOT NULL,
    category TEXT DEFAULT '',
    mapped_subtasks_json TEXT DEFAULT '[]',
    target_paths_json TEXT DEFAULT '[]',
    why_hard_to_find TEXT DEFAULT '',
    reference_note TEXT DEFAULT '',
    reviewed_by TEXT DEFAULT 'host_main',
    is_seed INTEGER DEFAULT 0,
    round_num INTEGER DEFAULT 1,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (session_id, repo_lower)
);

CREATE TABLE IF NOT EXISTS snowball_cursors (
    session_id TEXT NOT NULL,
    seed_repo_lower TEXT NOT NULL,
    edge_type TEXT NOT NULL,
    expanded_at TEXT NOT NULL,
    PRIMARY KEY (session_id, seed_repo_lower, edge_type)
);

CREATE TABLE IF NOT EXISTS sparse_checkouts (
    repo_lower TEXT PRIMARY KEY,
    repo_full_name TEXT NOT NULL,
    local_path TEXT NOT NULL,
    paths_json TEXT DEFAULT '[]',
    updated_at TEXT NOT NULL
);
"""

VALUABLE_VERDICTS = {
    "direct_peer",
    "submodule_ref",
    "cross_domain_ref",
    "library_block",
    "qualified_backup",
}

CORE_VERDICTS = {
    "direct_peer",
    "submodule_ref",
    "cross_domain_ref",
    "library_block",
}

VERDICT_PRIORITY = {
    "direct_peer": 6,
    "submodule_ref": 5,
    "cross_domain_ref": 4,
    "library_block": 3,
    "qualified_backup": 2,
    "seed_only": 1,
    "irrelevant": 0,
}


class StateStore:
    """Async SQLite repository for gh-ref sessions, hits, evaluations, and repo cache."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        self._conn: aiosqlite.Connection | None = None

    async def __aenter__(self) -> StateStore:
        await self.connect()
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.close()

    async def connect(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = await aiosqlite.connect(str(self.db_path))
        self._conn.row_factory = aiosqlite.Row
        await self._conn.executescript(SCHEMA_SQL)
        # Backward-compatible schema migration for existing SQLite databases
        cur = await self._conn.execute("PRAGMA table_info(evaluations)")
        cols = {row["name"] for row in await cur.fetchall()}
        if "category" not in cols:
            await self._conn.execute("ALTER TABLE evaluations ADD COLUMN category TEXT DEFAULT ''")
        await self._conn.commit()

    async def close(self) -> None:
        if self._conn is not None:
            await self._conn.close()
            self._conn = None

    @property
    def conn(self) -> aiosqlite.Connection:
        if self._conn is None:
            raise RuntimeError("StateStore is not connected")
        return self._conn

    async def create_session(
        self,
        goal_text: str,
        workspace_digest: dict[str, Any] | None = None,
        session_id: str | None = None,
    ) -> str:
        sid = session_id or f"s_{uuid.uuid4().hex[:10]}"
        now = utcnow_iso()
        await self.conn.execute(
            """
            INSERT INTO sessions (session_id, goal_text, workspace_digest_json, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (sid, goal_text, json.dumps(workspace_digest or {}, ensure_ascii=False), now, now),
        )
        await self.conn.commit()
        return sid

    async def get_session(self, session_id: str) -> dict[str, Any] | None:
        cur = await self.conn.execute("SELECT * FROM sessions WHERE session_id = ?", (session_id,))
        row = await cur.fetchone()
        if not row:
            return None
        return {
            "session_id": row["session_id"],
            "goal_text": row["goal_text"],
            "workspace_digest": json.loads(row["workspace_digest_json"] or "{}"),
            "query_matrix": json.loads(row["query_matrix_json"] or "{}"),
            "round_count": row["round_count"],
            "status": row["status"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    async def update_session_matrix(
        self, session_id: str, query_matrix: dict[str, Any], round_num: int | None = None
    ) -> None:
        now = utcnow_iso()
        if round_num is not None:
            await self.conn.execute(
                """
                UPDATE sessions
                SET query_matrix_json = ?, round_count = ?, updated_at = ?
                WHERE session_id = ?
                """,
                (json.dumps(query_matrix, ensure_ascii=False), round_num, now, session_id),
            )
        else:
            await self.conn.execute(
                """
                UPDATE sessions
                SET query_matrix_json = ?, updated_at = ?
                WHERE session_id = ?
                """,
                (json.dumps(query_matrix, ensure_ascii=False), now, session_id),
            )
        await self.conn.commit()

    async def increment_round(self, session_id: str) -> int:
        sess = await self.get_session(session_id)
        if not sess:
            raise KeyError(f"Unknown session: {session_id}")
        next_round = int(sess["round_count"]) + 1
        await self.conn.execute(
            "UPDATE sessions SET round_count = ?, updated_at = ? WHERE session_id = ?",
            (next_round, utcnow_iso(), session_id),
        )
        await self.conn.commit()
        return next_round

    async def upsert_repos(self, repos: list[RepoRecord]) -> None:
        if not repos:
            return
        rows = [
            (
                r.repo_full_name,
                r.repo_full_name.lower(),
                r.html_url or f"https://github.com/{r.repo_full_name}",
                r.owner or r.repo_full_name.split("/")[0],
                r.name or r.repo_full_name.split("/")[-1],
                r.description,
                r.stars,
                r.forks,
                1 if r.archived else 0,
                1 if r.is_fork else 0,
                r.parent_full_name,
                r.default_branch,
                r.created_at,
                r.pushed_at,
                r.license_spdx,
                r.primary_lang,
                json.dumps(r.languages, ensure_ascii=False),
                json.dumps(r.topics, ensure_ascii=False),
                json.dumps(r.manifest_deps, ensure_ascii=False),
                json.dumps(r.root_entries, ensure_ascii=False),
                r.code_file_count,
                r.total_size_kb,
                r.readme_length,
                r.readme_excerpt,
                json.dumps(r.code_headers, ensure_ascii=False),
                json.dumps(r.deep_tree, ensure_ascii=False),
                r.junk_status,
                r.junk_reason,
                json.dumps(r.risk_badges, ensure_ascii=False),
                r.fetched_at,
            )
            for r in repos
        ]
        await self.conn.executemany(
            """
            INSERT INTO repos (
                repo_full_name, repo_lower, html_url, owner, name, description,
                stars, forks, archived, is_fork, parent_full_name, default_branch,
                created_at, pushed_at, license_spdx, primary_lang, languages_json,
                topics_json, manifest_deps_json, root_entries_json, code_file_count,
                total_size_kb, readme_length, readme_excerpt, code_headers_json,
                deep_tree_json, junk_status, junk_reason, risk_badges_json, fetched_at
            ) VALUES (
                ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?,
                ?, ?, ?, ?,
                ?, ?, ?, ?,
                ?, ?, ?, ?, ?
            )
            ON CONFLICT(repo_lower) DO UPDATE SET
                repo_full_name = excluded.repo_full_name,
                html_url = excluded.html_url,
                description = excluded.description,
                stars = excluded.stars,
                forks = excluded.forks,
                archived = excluded.archived,
                is_fork = excluded.is_fork,
                parent_full_name = excluded.parent_full_name,
                default_branch = excluded.default_branch,
                created_at = COALESCE(excluded.created_at, repos.created_at),
                pushed_at = COALESCE(excluded.pushed_at, repos.pushed_at),
                license_spdx = excluded.license_spdx,
                primary_lang = excluded.primary_lang,
                languages_json = excluded.languages_json,
                topics_json = excluded.topics_json,
                manifest_deps_json = CASE
                    WHEN excluded.manifest_deps_json != '[]' THEN excluded.manifest_deps_json
                    ELSE repos.manifest_deps_json
                END,
                root_entries_json = CASE
                    WHEN excluded.root_entries_json != '[]' THEN excluded.root_entries_json
                    ELSE repos.root_entries_json
                END,
                code_file_count = MAX(excluded.code_file_count, repos.code_file_count),
                total_size_kb = excluded.total_size_kb,
                readme_length = MAX(excluded.readme_length, repos.readme_length),
                readme_excerpt = CASE
                    WHEN excluded.readme_excerpt != '' THEN excluded.readme_excerpt
                    ELSE repos.readme_excerpt
                END,
                code_headers_json = CASE
                    WHEN excluded.code_headers_json != '{}' THEN excluded.code_headers_json
                    ELSE repos.code_headers_json
                END,
                deep_tree_json = CASE
                    WHEN excluded.deep_tree_json != '[]' THEN excluded.deep_tree_json
                    ELSE repos.deep_tree_json
                END,
                junk_status = excluded.junk_status,
                junk_reason = excluded.junk_reason,
                risk_badges_json = excluded.risk_badges_json,
                fetched_at = excluded.fetched_at
            """,
            rows,
        )
        await self.conn.commit()

    def _row_to_repo(self, row: aiosqlite.Row) -> RepoRecord:
        return RepoRecord(
            repo_full_name=row["repo_full_name"],
            html_url=row["html_url"],
            owner=row["owner"],
            name=row["name"],
            description=row["description"] or "",
            stars=row["stars"],
            forks=row["forks"],
            archived=bool(row["archived"]),
            is_fork=bool(row["is_fork"]),
            parent_full_name=row["parent_full_name"],
            default_branch=row["default_branch"] or "main",
            created_at=row["created_at"],
            pushed_at=row["pushed_at"],
            license_spdx=row["license_spdx"],
            primary_lang=row["primary_lang"],
            languages=json.loads(row["languages_json"] or "{}"),
            topics=json.loads(row["topics_json"] or "[]"),
            manifest_deps=json.loads(row["manifest_deps_json"] or "[]"),
            root_entries=json.loads(row["root_entries_json"] or "[]"),
            code_file_count=row["code_file_count"],
            total_size_kb=row["total_size_kb"],
            readme_length=row["readme_length"],
            readme_excerpt=row["readme_excerpt"] or "",
            code_headers=json.loads(row["code_headers_json"] or "{}"),
            deep_tree=json.loads(row["deep_tree_json"] or "[]"),
            junk_status=row["junk_status"],
            junk_reason=row["junk_reason"] or "",
            risk_badges=json.loads(row["risk_badges_json"] or "[]"),
            fetched_at=row["fetched_at"],
        )

    async def get_cached_repos(self, repo_names: list[str]) -> dict[str, RepoRecord]:
        if not repo_names:
            return {}
        lowers = [r.lower() for r in repo_names]
        result: dict[str, RepoRecord] = {}
        # Chunk SQL IN clause safely
        for i in range(0, len(lowers), 400):
            chunk = lowers[i : i + 400]
            placeholders = ",".join("?" for _ in chunk)
            cur = await self.conn.execute(
                f"SELECT * FROM repos WHERE repo_lower IN ({placeholders})", chunk
            )
            for row in await cur.fetchall():
                rec = self._row_to_repo(row)
                result[rec.repo_full_name.lower()] = rec
        return result

    async def add_hits(self, session_id: str, hits: list[RecallHit], round_num: int = 1) -> int:
        if not hits:
            return 0
        now = utcnow_iso()
        inserted = 0
        for h in hits:
            cur = await self.conn.execute(
                """
                INSERT OR IGNORE INTO session_hits (
                    session_id, repo_full_name, repo_lower, round_num,
                    channel, query_or_seed, rank, subtask_ids_json,
                    snippet, extra_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    session_id,
                    h.repo_full_name,
                    h.repo_full_name.lower(),
                    round_num,
                    h.channel,
                    h.query_or_seed[:300],
                    h.rank,
                    json.dumps(h.subtask_ids, ensure_ascii=False),
                    h.snippet[:300],
                    json.dumps(h.extra, ensure_ascii=False),
                    now,
                ),
            )
            inserted += cur.rowcount
        await self.conn.commit()
        return inserted

    async def get_session_hit_repos(self, session_id: str, round_num: int | None = None) -> list[str]:
        if round_num is not None:
            cur = await self.conn.execute(
                "SELECT DISTINCT repo_full_name FROM session_hits WHERE session_id = ? AND round_num = ?",
                (session_id, round_num),
            )
        else:
            cur = await self.conn.execute(
                "SELECT DISTINCT repo_full_name FROM session_hits WHERE session_id = ?",
                (session_id,),
            )
        return [r["repo_full_name"] for r in await cur.fetchall()]

    async def get_session_hits_grouped(self, session_id: str) -> dict[str, list[dict[str, Any]]]:
        cur = await self.conn.execute(
            "SELECT * FROM session_hits WHERE session_id = ? ORDER BY round_num ASC, rank ASC",
            (session_id,),
        )
        grouped: dict[str, list[dict[str, Any]]] = {}
        for row in await cur.fetchall():
            key = row["repo_lower"]
            grouped.setdefault(key, []).append(
                {
                    "repo_full_name": row["repo_full_name"],
                    "round_num": row["round_num"],
                    "channel": row["channel"],
                    "query_or_seed": row["query_or_seed"],
                    "rank": row["rank"],
                    "subtask_ids": json.loads(row["subtask_ids_json"] or "[]"),
                    "snippet": row["snippet"] or "",
                    "extra": json.loads(row["extra_json"] or "{}"),
                }
            )
        return grouped

    async def save_evaluations(self, session_id: str, evals: list[EvaluationRecord]) -> int:
        if not evals:
            return 0
        rows = [
            (
                session_id,
                e.repo_full_name,
                e.repo_full_name.lower(),
                e.verdict,
                e.category,
                json.dumps(e.mapped_subtasks, ensure_ascii=False),
                json.dumps(e.target_paths, ensure_ascii=False),
                e.why_hard_to_find,
                e.reference_note,
                e.reviewed_by,
                1 if e.is_seed else 0,
                e.round_num,
                e.updated_at,
            )
            for e in evals
        ]
        await self.conn.executemany(
            """
            INSERT INTO evaluations (
                session_id, repo_full_name, repo_lower, verdict, category,
                mapped_subtasks_json, target_paths_json, why_hard_to_find,
                reference_note, reviewed_by, is_seed, round_num, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(session_id, repo_lower) DO UPDATE SET
                verdict = excluded.verdict,
                category = CASE
                    WHEN excluded.category != '' THEN excluded.category
                    ELSE evaluations.category
                END,
                mapped_subtasks_json = excluded.mapped_subtasks_json,
                target_paths_json = excluded.target_paths_json,
                why_hard_to_find = CASE
                    WHEN excluded.why_hard_to_find != '' THEN excluded.why_hard_to_find
                    ELSE evaluations.why_hard_to_find
                END,
                reference_note = CASE
                    WHEN excluded.reference_note != '' THEN excluded.reference_note
                    ELSE evaluations.reference_note
                END,
                reviewed_by = excluded.reviewed_by,
                is_seed = MAX(excluded.is_seed, evaluations.is_seed),
                round_num = evaluations.round_num,
                updated_at = excluded.updated_at
            """,
            rows,
        )
        await self.conn.commit()
        return len(rows)

    async def get_evaluations(self, session_id: str) -> dict[str, EvaluationRecord]:
        cur = await self.conn.execute(
            "SELECT * FROM evaluations WHERE session_id = ?", (session_id,)
        )
        out: dict[str, EvaluationRecord] = {}
        for row in await cur.fetchall():
            rec = EvaluationRecord(
                repo_full_name=row["repo_full_name"],
                verdict=row["verdict"],
                category=row["category"] or "",
                mapped_subtasks=json.loads(row["mapped_subtasks_json"] or "[]"),
                target_paths=json.loads(row["target_paths_json"] or "[]"),
                why_hard_to_find=row["why_hard_to_find"] or "",
                reference_note=row["reference_note"] or "",
                reviewed_by=row["reviewed_by"] or "host_main",
                is_seed=bool(row["is_seed"]),
                round_num=row["round_num"],
                updated_at=row["updated_at"],
            )
            out[rec.repo_full_name.lower()] = rec
        return out

    async def get_all_seen_repos_global(self, exclude_session: str | None = None) -> set[str]:
        if exclude_session:
            cur = await self.conn.execute(
                "SELECT DISTINCT repo_lower FROM evaluations WHERE session_id != ?",
                (exclude_session,),
            )
        else:
            cur = await self.conn.execute("SELECT DISTINCT repo_lower FROM evaluations")
        return {r["repo_lower"] for r in await cur.fetchall()}

    async def get_expanded_cursors(self, session_id: str) -> set[tuple[str, str]]:
        cur = await self.conn.execute(
            "SELECT seed_repo_lower, edge_type FROM snowball_cursors WHERE session_id = ?",
            (session_id,),
        )
        return {(r["seed_repo_lower"], r["edge_type"]) for r in await cur.fetchall()}

    async def mark_cursor_expanded(self, session_id: str, seed_repo: str, edge_type: str) -> None:
        await self.conn.execute(
            """
            INSERT OR IGNORE INTO snowball_cursors (session_id, seed_repo_lower, edge_type, expanded_at)
            VALUES (?, ?, ?, ?)
            """,
            (session_id, seed_repo.lower(), edge_type, utcnow_iso()),
        )
        await self.conn.commit()

    async def compute_convergence(
        self, session_id: str, round_num: int, threshold: float = 0.05
    ) -> ConvergenceMetrics:
        evals = await self.get_evaluations(session_id)
        valuable = [e for e in evals.values() if e.verdict in VALUABLE_VERDICTS]
        total_v = len(valuable)
        new_v = sum(1 for e in valuable if e.round_num == round_num)
        if total_v == 0:
            gain = 1.0 if round_num == 1 else 0.0
        else:
            gain = new_v / total_v

        converged = round_num >= 2 and gain < threshold
        reason = (
            f"Round {round_num} marginal gain {gain:.1%} < {threshold:.0%} threshold"
            if converged
            else f"Round {round_num} marginal gain {gain:.1%} (new={new_v}, total={total_v})"
        )
        return ConvergenceMetrics(
            round_num=round_num,
            new_valuable_count=new_v,
            total_valuable_count=total_v,
            marginal_gain=gain,
            threshold=threshold,
            converged=converged,
            reason=reason,
        )

    async def record_sparse_checkout(
        self, repo_full_name: str, local_path: str, paths: list[str]
    ) -> None:
        await self.conn.execute(
            """
            INSERT INTO sparse_checkouts (repo_lower, repo_full_name, local_path, paths_json, updated_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(repo_lower) DO UPDATE SET
                local_path = excluded.local_path,
                paths_json = excluded.paths_json,
                updated_at = excluded.updated_at
            """,
            (
                repo_full_name.lower(),
                repo_full_name,
                local_path,
                json.dumps(paths, ensure_ascii=False),
                utcnow_iso(),
            ),
        )
        await self.conn.commit()

    async def get_sparse_checkouts(self) -> dict[str, dict[str, Any]]:
        cur = await self.conn.execute("SELECT * FROM sparse_checkouts")
        out: dict[str, dict[str, Any]] = {}
        for row in await cur.fetchall():
            out[row["repo_lower"]] = {
                "repo_full_name": row["repo_full_name"],
                "local_path": row["local_path"],
                "paths": json.loads(row["paths_json"] or "[]"),
                "updated_at": row["updated_at"],
            }
        return out
