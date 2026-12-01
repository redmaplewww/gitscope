"""gh-ref Production Workflow Orchestrator (Plan A + B + C switches).

Invoked via Antigravity `run_workflow` tool with `ScriptPath` and `Args`.
Eliminates Host Main multi-turn bloat by executing CLI stages in Python and fanning out
parallel schema-validated workflow agents whose outputs are persisted directly to disk
and merged losslessly via `gh-ref candidates merge-shards`.

Supported Args:
  mode: "live" (full multi-round recall + snowball + convergence) | "canary_replay" (frozen shards A/B test)
  session_id: str
  db_path: str
  goal: str
  subtasks_desc: str
  plan_path: str (required in live mode)
  output_map: str (Battle Map .md output path)
  work_dir: str (scratch/evals output directory)
  # Plan A/B/C toggles:
  head_model: "inherit" | "flash" | "flash_lite" (default "flash")
  tail_model: "flash" | "flash_lite" (default "flash")
  snowball_model: "flash" | "flash_lite" (default "flash")
  compact_output: bool (Plan C1: omit reason for qualified_backup, concise <=15-char note for core)
  r2_prefilter: bool (Plan C2: route low-lexical-overlap snowball author_stars to snowball_model)
  max_rounds: int (default 3)
  exhaustive: bool (default False)
  canary_shards: list[dict] (only for mode="canary_replay": [{"name","path","kind"}])
"""

import json
import shutil
import subprocess
from pathlib import Path

WORK_DIR = Path(args["work_dir"])
WORK_DIR.mkdir(parents=True, exist_ok=True)
MODE = args.get("mode", "live")
SESSION_ID = args["session_id"]
DB_PATH = args["db_path"]
GOAL = args["goal"]
SUBTASKS_DESC = args["subtasks_desc"]
HEAD_MODEL = args.get("head_model", "flash")
TAIL_MODEL = args.get("tail_model", "flash")
SNOWBALL_MODEL = args.get("snowball_model", "flash")
# Canary-verified adoption gate: Plan C1 (compact_output=True) PASSES (99% core recall, -49% output tokens);
# Plan C2 (flash_lite) FAILED (66.7% snowball recall, 95.2% tail FP) and is NOT enabled by default.
COMPACT_OUTPUT = bool(args.get("compact_output", True))
MAX_ROUNDS = int(args.get("max_rounds", 3))
EXHAUSTIVE = bool(args.get("exhaustive", False))


def run_cli(cmd_args: list[str]) -> dict:
    cli_bin = shutil.which("gitscope") or shutil.which("gh-ref")
    base_cmd = [cli_bin] if cli_bin else ["uv", "run", "gitscope"]
    proc = subprocess.run(
        [*base_cmd, *cmd_args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"gh-ref {' '.join(cmd_args)} failed ({proc.returncode}): {proc.stderr[:600]}")
    out = proc.stdout.strip()
    if not out:
        return {}
    # Extract last JSON object if multiple printed
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        idx = out.rfind("\n{")
        if idx != -1:
            return json.loads(out[idx + 1 :])
        return {"raw": out[:500]}


def build_schema(compact: bool) -> dict:
    if compact:
        return {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "r": {"type": "string", "description": "owner/repo"},
                    "v": {
                        "type": "string",
                        "enum": [
                            "direct_peer",
                            "submodule_ref",
                            "cross_domain_ref",
                            "library_block",
                            "qualified_backup",
                        ],
                    },
                    "c": {
                        "type": "string",
                        "description": "简洁清晰的中文功能/领域分类标签（<=12字，同类仓保持一致命名）",
                    },
                    "s": {"type": "array", "items": {"type": "string"}},
                    "n": {"type": "string", "description": "Core: <=15字简评; qualified_backup: 留空字符串"},
                    "seed": {"type": "boolean"},
                },
                "required": ["r", "v", "c", "s", "n", "seed"],
            },
        }
    return {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {
                "repo_full_name": {"type": "string"},
                "verdict": {
                    "type": "string",
                    "enum": [
                        "direct_peer",
                        "submodule_ref",
                        "cross_domain_ref",
                        "library_block",
                        "qualified_backup",
                    ],
                },
                "category": {"type": "string"},
                "mapped_subtasks": {"type": "array", "items": {"type": "string"}},
                "reference_note": {"type": "string"},
                "is_seed": {"type": "boolean"},
            },
            "required": ["repo_full_name", "verdict", "category", "mapped_subtasks", "reference_note", "is_seed"],
        },
    }


def build_prompt(shard_path: str, kind: str, compact: bool) -> str:
    snowball_warn = (
        "\n- Note: This shard is from 2-hop snowball expansion (many `author_stars` are unrelated general dev tools). "
        "Omit clearly unrelated repos, BUT carefully inspect EVERY `readme_link`, `active_fork`, `user_list`, and "
        "niche/academic/domain repo so zero genuine discoveries are missed!"
        if kind == "snowball"
        else ""
    )
    if compact:
        out_rules = (
            "Return ONLY qualified repos via `finish` using compact keys (`r`, `v`, `c`, `s`, `n`, `seed`):\n"
            "- `c`: Assign a clean, concise Chinese domain/function category label (<=12 chars, consistent across similar repos).\n"
            "- `s`: List matching subtask IDs (e.g. `[\"S1\"]`, `[\"S2\",\"S4\"]`).\n"
            "- `n`: For core verdicts (`direct_peer`/`submodule_ref`/`cross_domain_ref`/`library_block`), write a concise <=15-char Chinese note; for `qualified_backup`, set `n` to `\"\"`.\n"
            "- `seed`: Set `true` ONLY for standout domain anchors across all subtasks (at most 6 per shard)."
        )
    else:
        out_rules = (
            "Return ONLY qualified repos via `finish` using keys "
            "(`repo_full_name`, `verdict`, `category`, `mapped_subtasks`, `reference_note`, `is_seed`):\n"
            "- `category`: Assign a clean, concise Chinese domain/function category label (<=12 chars).\n"
            "- Write a concise 1-sentence Chinese `reference_note`.\n"
            "- Set `is_seed: true` ONLY for standout domain anchors (at most 6 per shard)."
        )

    return (
        f"Screen candidate shard `{shard_path}`.\n\n"
        f"Execution budget (STRICT): Read `{shard_path}` with `read_file` (omit StartLine/EndLine; if truncated at the byte limit, read the remaining ByteOffset so ZERO cards at the end are missed). "
        f"Judge ONLY from the Fingerprint Cards inside the shard; NEVER call `search_web` or extra lookup tools. "
        f"Immediately return your verdict array via `finish` once you have read all cards.\n\n"
        f"Target Goal: {GOAL}\n"
        f"Subtasks:\n{SUBTASKS_DESC}\n\n"
        f"Screening Rules (RECALL FIRST — FINDING REPOS IS PRIORITY #1, ZERO BLIND DROP):\n"
        f"- NEVER drop 0-star, archived, old, 0-byte-README, or unlicensed repos if genuinely relevant!\n"
        f"- Classify EVERY relevant repo into:\n"
        f"  - `direct_peer`: Direct end-to-end match for the target goal or a core subtask\n"
        f"  - `submodule_ref`: Directly reusable component, plugin, benchmark, skill pack, rulebook, or active fork enhancement\n"
        f"  - `cross_domain_ref`: Cross-domain isomorphic inspiration or adjacent architecture\n"
        f"  - `library_block`: Underlying solver/engine/library solving the core technical sub-problem\n"
        f"  - `qualified_backup`: Borderline relevant, awesome-list/curated hub, or lightweight personal reference\n"
        f"- Omit clearly irrelevant repos.{snowball_warn}\n\n"
        f"{out_rules}"
    )


def pick_model(kind: str) -> str:
    if kind == "head":
        return HEAD_MODEL
    if kind == "snowball":
        return SNOWBALL_MODEL
    return TAIL_MODEL


SCHEMA = build_schema(COMPACT_OUTPUT)

if MODE == "canary_replay":
    phase("Canary Parallel Screening")
    shards = args["canary_shards"]

    async def _screen_one(item: dict) -> dict:
        m = pick_model(item["kind"])
        verdicts = await agent(
            prompt=build_prompt(item["path"], item["kind"], COMPACT_OUTPUT),
            schema=SCHEMA,
            role=f"Canary {item['name']} ({m})",
            type_name="research",
            model=m,
        )
        out_file = WORK_DIR / f"{item['name']}.json"
        out_file.write_text(json.dumps(verdicts, ensure_ascii=False, indent=2), encoding="utf-8")
        log(f"[{item['name']}] model={m} compact={COMPACT_OUTPUT} -> {len(verdicts)} kept")
        return {"name": item["name"], "model": m, "count": len(verdicts), "file": str(out_file)}

    results = await parallel(shards, _screen_one)
    print(json.dumps({"mode": "canary_replay", "results": results}, ensure_ascii=False, indent=2))

else:
    # Full end-to-end live mode
    phase("Round 1 Recall & Shard")
    run_cli(["session", "init", "--session-id", SESSION_ID, "--goal", GOAL, "--db", DB_PATH])
    recall_cmd = ["recall", "run", "--session", SESSION_ID, "--plan", args["plan_path"], "--round", "1", "--db", DB_PATH]
    if EXHAUSTIVE:
        recall_cmd.append("--exhaustive")
    r1_stats = run_cli(recall_cmd)
    log(f"R1 recall: {r1_stats.get('total_unique_session_repos')} unique repos")

    if args.get("web_seeds_file"):
        run_cli([
            "recall", "ingest-text", "--session", SESSION_ID,
            "--file", args["web_seeds_file"], "--source", "host_search_web",
            "--round", "1", "--db", DB_PATH,
        ])

    for rnum in range(1, MAX_ROUNDS + 1):
        phase(f"Round {rnum} Screen & Merge")
        shard_dir = WORK_DIR / f"shards_r{rnum}"
        verdict_dir = WORK_DIR / f"verdicts_r{rnum}"
        verdict_dir.mkdir(parents=True, exist_ok=True)
        shard_info = run_cli([
            "candidates", "shard", "--session", SESSION_ID,
            "--head-size", "60", "--shard-size", "65",
            "--out-dir", str(shard_dir), "--db", DB_PATH,
        ])
        tasks = []
        if shard_info.get("head_count", 0) > 0:
            tasks.append({"name": "head", "path": shard_info["head_file"], "kind": "head" if rnum == 1 else "snowball"})
        for idx, tf in enumerate(shard_info.get("tail_shard_files", []), start=1):
            tasks.append({"name": f"shard_{idx:02d}", "path": tf, "kind": "tail" if rnum == 1 else "snowball"})

        if not tasks:
            log(f"Round {rnum}: 0 unreviewed candidates, stopping.")
            break

        async def _run_shard(item: dict) -> dict:
            m = pick_model(item["kind"])
            verdicts = await agent(
                prompt=build_prompt(item["path"], item["kind"], COMPACT_OUTPUT),
                schema=SCHEMA,
                role=f"R{rnum} {item['name']} ({m})",
                type_name="research",
                model=m,
            )
            out_file = verdict_dir / f"{item['name']}.json"
            out_file.write_text(json.dumps(verdicts, ensure_ascii=False, indent=2), encoding="utf-8")
            return {"name": item["name"], "count": len(verdicts)}

        await parallel(tasks, _run_shard)
        merge_res = run_cli([
            "candidates", "merge-shards", "--session", SESSION_ID,
            "--input", str(verdict_dir), "--round", str(rnum),
            "--mark-unlisted-irrelevant", "--db", DB_PATH,
        ])
        conv = merge_res.get("convergence", {})
        log(f"Round {rnum} merged: +{conv.get('new_valuable_count')} / total={conv.get('total_valuable_count')} | {conv.get('reason')}")
        if rnum >= 2 and conv.get("converged"):
            break
        if rnum < MAX_ROUNDS:
            phase(f"Round {rnum + 1} Snowball")
            sb_cmd = ["snowball", "run", "--session", SESSION_ID, "--db", DB_PATH]
            if EXHAUSTIVE:
                sb_cmd.append("--exhaustive")
            sb_res = run_cli(sb_cmd)
            log(f"Snowball R{rnum + 1}: +{sb_res.get('new_hit_rows_inserted')} hits, newly_profiled={sb_res.get('newly_profiled_repos')}")

    phase("Curate Stratified Landscape & Spotlight Picks (5-10)")
    curator_pack_path = WORK_DIR / "curator_pack.json"
    picks_path = WORK_DIR / "curated_picks.json"
    run_cli([
        "report", "curator-pack", "--session", SESSION_ID,
        "--top", "44", "--output", str(curator_pack_path), "--db", DB_PATH,
    ])
    curator_schema = {
        "type": "object",
        "properties": {
            "title": {"type": "string", "description": "简短平实的简报标题（<=22字，无Emoji）"},
            "strategy_note": {"type": "string", "description": "2-4句平实选型思路：主动交代整体生态格局、各分层分布与为何选这几个组合"},
            "landscape_layers": {
                "type": "array",
                "minItems": 2,
                "maxItems": 6,
                "items": {
                    "type": "object",
                    "properties": {
                        "layer_name": {"type": "string", "description": "清晰分层名称，如 微观分子动力学与DFT / 宏观CFD流体仿真"},
                        "repo_count": {"type": "integer", "description": "该层在全量合格池中的仓库总数（参考 subtask_summary / category_summary）"},
                        "summary": {"type": "string", "description": "1句客观概括该层开源成熟度与主要技术路线"},
                        "representatives": {"type": "array", "items": {"type": "string"}, "description": "2-4个代表性 owner/repo"},
                        "filter_subtask": {"type": "string", "description": "关联子任务ID如 S1/S2，可留空"},
                        "filter_category": {"type": "string", "description": "关联分类关键词，可留空"},
                    },
                    "required": ["layer_name", "repo_count", "summary", "representatives", "filter_subtask", "filter_category"],
                },
            },
            "picks": {
                "type": "array",
                "minItems": 5,
                "maxItems": 10,
                "items": {
                    "type": "object",
                    "properties": {
                        "repo_full_name": {"type": "string"},
                        "slot_label": {"type": "string", "description": "定位标签，如 微观计算 · 阿贡多智能体工作流"},
                        "fit_reason": {"type": "string", "description": "1-2句直白说明为何贴合用户本次目的，禁AI套话"},
                        "takeaway_paths": {"type": "array", "items": {"type": "string"}},
                        "caveat": {"type": "string", "description": "1句真实局限或注意项（协议/语境/依赖/缺陷）"},
                    },
                    "required": ["repo_full_name", "slot_label", "fit_reason", "takeaway_paths", "caveat"],
                },
            },
        },
        "required": ["title", "strategy_note", "landscape_layers", "picks"],
    }
    curated_obj = await agent(
        prompt=(
            f"Read `{curator_pack_path}` with `read_file` once. Do NOT call `search_web`.\n\n"
            f"You are a senior engineer writing a terse, honest repo selection brief for a teammate.\n"
            f"User Goal: {GOAL}\n"
            f"Subtasks:\n{SUBTASKS_DESC}\n\n"
            f"Required deliverables:\n"
            f"1. `landscape_layers` (3-6 layers): Actively stratify and summarize ALL found repositories using `subtask_summary` and `category_summary` in the pack, "
            f"so the reader immediately sees the full picture (how many repos exist in each layer/subdomain and top representatives) without thinking any rich area is missing!\n"
            f"2. `picks` (STRICTLY 5 to 10, target 8): Pick the strongest complementary repositories across ALL major layers relevant to the user's goal "
            f"(NEVER let one subdomain monopolize Page 1 unless the user only asked for one subfield; include proven high-impact labs AND hidden 0-star/0-README gems!).\n"
            f"Anti-AI-slop rules: NO emojis, NO hype words ('赋能', '一站式', '颠覆', '全方位', '深度剖析'). "
            f"Every pick MUST state a candid `caveat` (license, language scope, maintenance, or limitation). "
            f"Return via `finish`."
        ),
        schema=curator_schema,
        role="Curate Stratified Landscape & Picks",
        type_name="research",
        model=HEAD_MODEL,
    )
    picks_path.write_text(json.dumps(curated_obj, ensure_ascii=False, indent=2), encoding="utf-8")

    phase("Render Editorial HTML & Markdown Report")
    render_res = run_cli([
        "report", "render", "--session", SESSION_ID,
        "--format", "both", "--picks", str(picks_path),
        "--output", args["output_map"], "--db", DB_PATH,
    ])
    print(json.dumps(render_res, ensure_ascii=False, indent=2))
