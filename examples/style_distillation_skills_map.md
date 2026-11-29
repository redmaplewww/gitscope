# 🗺️ 开源参考全景作战地图：文风蒸馏 Skill：从作者范文/历史文章提取可执行写作风格指纹，仿写并去AI味质检

> **会话 ID**：`style01` · **探索轮次**：2 轮 · **收敛状态**：Round 2 marginal gain 11.3% (new=6, total=53)
> **完整性审计**：共触达 **898** 个独立仓库，硬红线剔除空壳/模板/投毒 **16** 个，主从大模型 100% 审阅 **882** 个，精选高价值参考 **53** 个。

## 一、 🎯 全貌直接对标池（Direct Peers）

| 仓库 | 状态 / 协议 / 排雷标 | 捕获通道 & 防漏来源 | 核心参考价值 | 本地检出 |
| :--- | :--- | :--- | :--- | :--- |
| **[jzOcb/writing-style-skill](https://github.com/jzOcb/writing-style-skill)** | ★276 · Python · NoLicense · 2026-03 · [⚠️无开源协议·仅限借鉴思路] | 无开源协议标签，通过 SKILL.md 代码指纹与直搜双路共振命中 (`gh_code_fingerprint, gh_repo_direct`) | 【自进化闭环标杆】内置自动观察与迭代学习（AI写 -> 你改 -> observe.py 对比 Diff -> improve.py 自动提炼新规则回写 SKILL.md） | `SKILL.md`, `scripts/observe.py`, `scripts/improve.py` |
| **[oscar-wang-xin/xin-skills](https://github.com/oscar-wang-xin/xin-skills)** | ★43 · ? · MIT · 2026-11 | 中文网文文风合集，通过中文直搜与 search_web 命中 (`gh_repo_direct, host_search_web`) | MIT 协议，展示「十维写作风格规范」实战成品库（含诡秘之主、仙逆、求魔等大量已蒸馏好的 SKILL.md + references 样例） | `docs/triggers.md` |
| **[XTmingyue/wenfeng-skill](https://github.com/XTmingyue/wenfeng-skill)** | ★29 · ? · MIT · 2026-05 | 中文拼音命名 wenfeng-skill，由 SKILL.md 文风指纹与中文社区双路捕获 (`gh_code_fingerprint, host_search_web`) | MIT 协议，专注从整本书或长篇作品中系统提炼叙事模型与语言指纹并生成创作 Skill | `SKILL.md` |
| **[shannhk/writing-voice-skill](https://github.com/shannhk/writing-voice-skill)** | ★28 · ? · NoLicense · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | 低星无协议仓，藏在长尾分片 1 (`gh_repo_direct`) | 通过 6 层认知考古（cognitive archaeology）提炼写作 DNA，输出严格 JSON Schema 画像 + Markdown 报告 | `references/json-schema.md` |
| **[swaylq/sunge-skill](https://github.com/swaylq/sunge-skill)** | ★21 · Python · NOASSERTION · 2026-08 · [⚠️无开源协议·仅限借鉴思路] | 21 星中文人物代号 sunge-skill，仅靠 SKILL.md 文风指纹捕获 (`gh_code_fingerprint`) | 单作者文风蒸馏高质量样例：含 style-dna.md、anti-cringe.md 忌讳库与 tools/self_test.py 自检脚本 | `references/style-dna.md`, `tools/self_test.py` |
| **[lout33/writing-style-skill](https://github.com/lout33/writing-style-skill)** | ★12 · ? · NoLicense · 2026-01 · [⚠️无开源协议·仅限借鉴思路] | 12 星纯 Markdown 技能仓，通过社区推荐捕获 (`host_search_web`) | 三步个人声音克隆工作流（导出真实聊天/邮件样本 -> 提炼规律 -> 固化为 my-style.md 注入所有对话） | `SKILL.md`, `references/my-style.md` |
| **[Guan-Yep/style-distiller](https://github.com/Guan-Yep/style-distiller)** | ★8 · Python · MIT · 2026-06 | 仅 8 星，靠中文社区 search_web 穿透命中 (`host_search_web`) | 【“造 Skill 的 Skill”范例】MIT 协议，输入 1~3 份 PDF/MD/DOCX 范文，通过 init_distillation.py 与输出模板自动化蒸馏出可复用专属写作 Skill | `SKILL.md`, `references/output_skill_template.md`, `scripts/init_distillation.py` |
| **[starrybodies/reword](https://github.com/starrybodies/reword)** | ★7 · Python · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | 7 星低曝光仓库，由长尾分片 2 捞出 (`gh_repo_direct`) | 从用户范文与修改反馈持续维护私有声音档案，配套 claims.py/editor.py/reword.py 形成起草与事实审校闭环 | `SKILL.md`, `reword.py`, `editor.py`, `claims.py` |
| **[lovstudio/style-clone-skill](https://github.com/lovstudio/style-clone-skill)** | ★5 · ? · NoLicense · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | 5 星中文社区推荐仓，由 search_web 穿透命中 (`host_search_web`) | 8 维度中文文风画像（句式节奏/段落/词汇/视角/情感/论证/修辞/基因）提取与带 Diff 说明的风格复刻 | `SKILL.md`, `skill.yaml` |
| **[jacquardlabs/voice-suite](https://github.com/jacquardlabs/voice-suite)** | ★3 · Shell · MIT · 2026-09 | 3 星多技能套件，藏在长尾分片 1 (`gh_repo_direct`) | MIT 协议 7-Skill 套件（语料挖掘 -> 构建声音档案 -> 生成 -> 语域一致性与 AI 痕迹脚本校验），带完整 DESIGN.md | `DESIGN.md` |
| **[chadboyda/writing-style](https://github.com/chadboyda/writing-style)** | ★2 · Python · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | 仅 2 星且无标准 SPDX 协议，常规按星排序完全看不到 (`gh_repo_direct, gh_repo_subtask`) | 【工程标杆】完整闭环的个人文风蒸馏 Skill：自动采集真实语料(build_corpus.py) + 定量文体学分析(stylometry.py) + 去 AI 味检查(check_ai_tells.py) + 评测集打分(evals/grade.py) | `SKILL.md`, `scripts/stylometry.py`, `scripts/check_ai_tells.py`, `evals/grade.py` |
| **[paultaki/voice-profile-builder](https://github.com/paultaki/voice-profile-builder)** | ★1 · ? · MIT · 2026-06 | 1 星新仓，藏在长尾分片 3 (`gh_repo_direct`) | MIT 协议，方法论亮点：强调必须使用「前 AI 时代干净语料（Pre-AI Corpus）」和口语转录源做蒸馏以防自我污染 | `SKILL.md`, `docs/WHY-PRE-AI-CORPUS.md`, `docs/SPOKEN-SOURCES.md` |
| **[rangrot/mydamnvoice](https://github.com/rangrot/mydamnvoice)** | ★1 · ? · MIT · 2026-03 | 1 星代号 mydamnvoice，藏在长尾分片 3 (`gh_repo_direct`) | MIT 协议，创新结合「交互访谈（interview-flow）+ 样本分析」双路建档，支持一键导出至 Claude/GPT/Gem/Perplexity | `SKILL.md`, `references/interview-flow.md`, `references/sample-analysis.md` |
| **[sahooayush23/sahoonizer](https://github.com/sahooayush23/sahoonizer)** | ★1 · Python · MIT · 2026-10 | 1 星代号 sahoonizer，由长尾分片 4 捞出 (`gh_repo_direct`) | MIT 协议，集成声音档案 + 编辑模式 + 事实保留去 AI 味 + 本地校验与 evals/cases.jsonl 评测集 | `docs/evaluation.md`, `evals/cases.jsonl` |
| **[shibu0x/parrot](https://github.com/shibu0x/parrot)** | ★1 · Python · MIT · 2026-10 | 仅 1 星且用动物代号 parrot 命名，排在第 401 位由长尾分片 3 捞出 (`gh_repo_subtask`) | 【全能轻量标杆】MIT 协议 Python+Skill 闭环：extract.py 语料抽取 + stats.py 定量文体学 + eval.py 评测 + socials.py 多平台改写 | `SKILL.md`, `scripts/extract.py`, `scripts/stats.py`, `scripts/eval.py` |
| **[WeMakeGood/extracting-voice-profiles](https://github.com/WeMakeGood/extracting-voice-profiles)** | ★1 · ? · MIT · 2026-05 | 1 星 MIT 精简模板仓，藏在长尾分片 1 (`gh_repo_direct`) | 结构极清晰的文风分析框架与画像模板，适合作为蒸馏提示词基座 | `SKILL.md`, `references/ANALYSIS-FRAMEWORK.md`, `references/PROFILE-TEMPLATE.md` |
| **[arndvs/voiceprint](https://github.com/arndvs/voiceprint)** | ★0 · Python · NoLicense · 2026-08 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 0 星无协议代号 voiceprint，由长尾分片 2 捞出 (`gh_repo_direct`) | 把原始语料经 extractor.py 抽取特征并由 assembler.py 自动组装成可加载的 SKILL.md（附单元测试） | `extractor.py`, `assembler.py`, `writeprint-generator.md` |
| **[fleetorders/hyphos](https://github.com/fleetorders/hyphos)** | ★0 · TypeScript · MIT · 2026-11 · [🌱0星冷门] | 0 星抽象代号 hyphos，由长尾分片 1 捞出 (`pkg_npm`) | TypeScript CLI：按语域（register-aware）提取声音档案、改写 AI 草稿并做定量保真度打分 | — |
| **[hyderhusainarastu/author-style-profile-mining](https://github.com/hyderhusainarastu/author-style-profile-mining)** | ★0 · Shell · MIT · 2026-11 · [🌱0星冷门] | 0 星且 GitHub 主语言标为 Shell（因 install.sh），常规检索易漏 (`gh_repo_direct`) | MIT 协议，从多篇语料挖掘可量化的节奏、过渡、模糊限制语与语域习惯，生成 DO/DON'T 风格档案 | — |
| **[Jingyang-Zhu/personal-academic-writing-skill](https://github.com/Jingyang-Zhu/personal-academic-writing-skill)** | ★0 · Python · MIT · 2026-08 · [🌱0星冷门] | 0 星学术垂域新作，由长尾分片 2 捞出 (`gh_repo_direct`) | MIT 协议，用 pypdf 从 LaTeX/PDF 论文自动蒸馏作者风格为可复用 SKILL.md、style_summary.json 与 pattern_cards.md | — |
| **[kerwin-li-8888/writing-style-extractor](https://github.com/kerwin-li-8888/writing-style-extractor)** | ★0 · Python · MIT · 2026-10 · [🌱0星冷门] | 0 星冷门仓，由长尾分片 1 子智能体救回 (`gh_repo_direct`) | 【中文+双语工程标杆】逆向蒸馏作者文风并产出带证据溯源的风格包：内置 style_stats.py 统计、evidence_check.py 证据校验与 blind_eval.py 盲测评估脚本及中文模板 | `SKILL.md`, `scripts/style_stats.py`, `scripts/evidence_check.py`, `scripts/blind_eval.py` |
| **[nemock/humaner](https://github.com/nemock/humaner)** | ★0 · Shell · MIT · 2026-11 · [🌱0星冷门] | 0 星极简高方法论仓，由长尾分片 4 捞出 (`gh_repo_direct`) | MIT 协议，提出反“过度模仿变漫画化（mannerism caricature）”设计：以经典写作工艺为主、个人声音档案作决胜约束 + AI 痕迹 Lint 层 | `skill/CRAFT.md`, `skill/VOICE-TEMPLATE.md`, `skill/LINT.md` |
| **[prateeks367/voicemoat-skills](https://github.com/prateeks367/voicemoat-skills)** | ★0 · ? · MIT · 2026-11 · [🌱0星冷门] | 0 星代号 voicemoat，埋在 awesome 列表第 580+ 位由长尾分片 5 救回 (`awesome_list`) | MIT 协议，独创「声音漂移审计（am-i-drifting）」与发布前文风一致性审查技能组 | `skills/am-i-drifting/`, `skills/audit-before-i-publish/` |
| **[redmaplewww/academic-en-writing](https://github.com/redmaplewww/academic-en-writing)** | ★0 · ? · MIT · 2026-11 · [🌱0星冷门] | 0 星独立仓（即你本人已建的学术英文文风蒸馏 Skill），由双路直搜自动命中 (`gh_repo_direct, gh_repo_subtask`) | MIT 协议，面向英文顶刊的 Exemplar 风格蒸馏协议 + 风格对齐起草/润色 + 语义级去 AI 味 | `SKILL.md`, `references/style-distillation-protocol.md` |
| **[samestrin/revoice-skill](https://github.com/samestrin/revoice-skill)** | ★0 · Python · MIT · 2026-11 · [🌱0星冷门] | 0 星新仓，藏在长尾分片 3 (`gh_repo_direct`) | MIT 协议 Python+Claude 插件，配套脚本从邮件与文档库批量构建个人声音档案 | — |

## 二、 🧩 按目标子任务拆解的参考矩阵

### 子任务 `st1`：文风/声音指纹提取与蒸馏（Style & Voice Distillation）
> 从历史文章或范文中提取句式节奏、词汇指纹、论证结构与忌讳规则，固化为可执行 Style Guide / SKILL.md

| 角色 | 仓库 | 状态 / 排雷标 | 重点路径 / 本地检出 | 具体参考价值 & 捕获来源 |
| :--- | :--- | :--- | :--- | :--- |
| 🧩 局部模块 | **[KKKKhazix/khazix-skills](https://github.com/KKKKhazix/khazix-skills)** | ★22670 · Python · MIT · 2026-11 | `khazix-writer/` | MIT 协议，知名科技博主数字生命卡兹克的公众号长文文风蒸馏成品参考 — *来源：个人多技能包，文风模块藏在 khazix-writer 子目录* (`host_search_web`) |
| 🧩 局部模块 | **[brycewang-stanford/Awesome-Journal-Skills](https://github.com/brycewang-stanford/Awesome-Journal-Skills)** | ★1474 · Stata · MIT · 2026-11 | — | MIT 协议，工业级多期刊文风包组织结构与验收测试（.maintenance/ACCEPTANCE-*.md）参考 — *来源：1.4k 星按 200+ 顶刊（AER/Nature/管理世界/经济研究）组织的学术技能大仓，由 SKILL.md 文风指纹捕获* (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[BrianRWagner/ai-marketing-claude-code-skills](https://github.com/BrianRWagner/ai-marketing-skills)** | ★464 · JavaScript · MIT · 2026-11 | `brand-voice-extractor/` | MIT 协议，brand-voice-extractor 子目录含完整 SKILL.md、references、sample-output.md 与辅助脚本 — *来源：464 星营销技能大合集，核心 brand-voice-extractor 藏在子目录中由分片 5 挖出* (`awesome_list`) |
| 🧩 局部模块 | **[jianshuo/claude-skills](https://github.com/jianshuo/claude-skills)** | ★147 · JavaScript · MIT · 2026-11 | `wangjianshuo-perspective/` | MIT 协议，展示如何将个人博客思想体系与语感蒸馏为可执行 SKILL.md + references + scripts — *来源：综合个人技能合集，作者观点与笔触蒸馏藏在 wangjianshuo-perspective 子目录* (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[zizhanovo/doubaoya-community](https://github.com/zizhanovo/doubaoya-community)** | ★14 · JavaScript · NOASSERTION · 2026-10 · [⚠️无开源协议·仅限借鉴思路] | `evals/baseline.json` | 含「创作DNA：定位问诊+文风蒸馏」、违禁词检测及 evals/baseline.json 基线评测 — *来源：14 星中文自媒体社区技能库，文风蒸馏藏在创作 DNA 子模块由分片 2 捞出* (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[alchaincyf/nuwa-skill](https://github.com/alchaincyf/nuwa-skill)** | ★39289 · Python · MIT · 2026-11 | `SKILL.md` | 【现象级跨界参考】MIT 协议，专门从人物公开著述/访谈中蒸馏「表达 DNA + 心智模型 + 决策启发式」并封装为可复用 SKILL.md — *来源：3.9 万星神话代号 nuwa-skill（女娲），完全不含 writing-style/文风 仓库名，仅靠 XTmingyue/wenfeng-skill 的 README 引用链二跳捕获！* (`snowball_readme_link`) |
| 🔄 跨界同构 | **[K-Dense-AI/mimeo](https://github.com/K-Dense-AI/mimeo)** | ★293 · Python · MIT · 2026-09 | `prompts/extract.md`, `prompts/cluster.md`, `prompts/critique.md`, `prompts/revision.md` | 【极强工程范式】MIT 协议，完整实现「文章/访谈摄取 -> 原文引证核验 -> 聚类合成 SKILL.md -> 0~10 分对抗批判与修订闭环」 — *来源：293 星代号 mimeo（油印机），定位为蒸馏技术专家为 SKILL.md，仅在二跳作者 Star 长尾分片 2 被救回！* (`snowball_author_stars`) |
| 🔄 跨界同构 | **[XTmingyue/harnessNovel](https://github.com/XTmingyue/harnessNovel)** | ★209 · Python · GPL-3.0 · 2026-08 · [⚖️GPL-3.0强传染协议] | `training/reference_analyzer.py`, `core/adaptation.py` | GPL-3.0，采用「拆书分析（reference_analyzer.py）+ 风格适配仿写（adaptation.py）」解决长篇写作缺乏特色与 AI 味重问题 — *来源：209 星网文连载 Agent，通过 wenfeng-skill 作者立项窗 Star 二跳捕获* (`snowball_author_stars`) |
| 🔄 跨界同构 | **[zy-zmc/tianming-skill](https://github.com/zy-zmc/tianming-skill)** | ★161 · PowerShell · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | `aesthetic/style-genesis.md`, `scripts/conflict-score.py` | 含 style-genesis.md 风格创生、ai-signature-blacklist.md 黑名单与 conflict-score.py 规则冲突检测 — *来源：中文小说写作技能生态且主语言标为 PowerShell，由分片 3 挖出* (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[ceetity/her-skill](https://github.com/ceetity/her-skill)** | ★97 · Python · MIT · 2026-04 | `skill_writer.py`, `anti_ai_rules.md` | MIT 协议，skill_writer.py 自动解析历史聊天语料并生成 SKILL.md + anti_ai_rules.md + phrase_blacklist.md — *来源：97 星情感对话人设项目（跨界），底层实际是聊天语料蒸馏器，由分片 2 挖出* (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[LI-Meng420/sociology_writing_skill](https://github.com/LI-Meng420/sociology_writing_skill)** | ★8 · Python · MIT · 2026-07 | `journal_profiles/shxyj.json`, `references/exemplar_sentences.md` | MIT 协议，把目标中文顶刊风格蒸馏为 JSON 档案 + 范例句库 + Python 覆盖度校验器，结构极规范 — *来源：8 星中文社会学期刊写作技能，由分片 4 跨界捞出* (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[chadboyda/proseweave](https://github.com/chadboyda/proseweave)** | ★0 · Python · MIT · 2026-11 · [🌱0星冷门] | `proseweave/` | MIT 协议纯 Python 文本连贯性（cohesion）、可读性与句式节奏（cadence）量化计算库，可直接用作蒸馏保真度引擎 — *来源：0 星纯 Python 文本节奏库，通过 chadboyda/writing-style 的 README 引用链二跳捕获* (`snowball_readme_link`) |
| 🧱 现成积木 | **[lambdalisue/kuchiyose](https://github.com/lambdalisue/kuchiyose)** | ★0 · Rust · MIT · 2026-11 · [🌱0星冷门] | — | Rust 定量文体学指标 crate（kuchiyose-metrics）+ 语域基线 + Claude 插件架构参考 — *来源：0 星日文代号 kuchiyose（口寄せ），由长尾分片 1 捞出* (`pkg_crates`) |
| 🧱 现成积木 | **[ziyaad-mallick/ghostwriter](https://github.com/ziyaad-mallick/ghostwriter)** | ★0 · Python · MIT · 2026-07 · [🌱0星冷门] | `ghostwriter/fingerprint.py`, `ghostwriter/scorer.py` | MIT 协议，完全不用大模型即可计算个人文本指纹并对新文稿打“像不像你”的客观分 — *来源：0 星无 LLM 统计版文风分析器* (`gh_repo_subtask`) |

### 子任务 `st2`：按文风指南仿写与风格迁移（Style-Aligned Ghostwriting & Transfer）
> 依据蒸馏的风格配置文件进行起草、改写、跨平台适配或学术/公众号/博客仿写

| 角色 | 仓库 | 状态 / 排雷标 | 重点路径 / 本地检出 | 具体参考价值 & 捕获来源 |
| :--- | :--- | :--- | :--- | :--- |
| 🧩 局部模块 | **[KKKKhazix/khazix-skills](https://github.com/KKKKhazix/khazix-skills)** | ★22670 · Python · MIT · 2026-11 | `khazix-writer/` | MIT 协议，知名科技博主数字生命卡兹克的公众号长文文风蒸馏成品参考 — *来源：个人多技能包，文风模块藏在 khazix-writer 子目录* (`host_search_web`) |
| 🧩 局部模块 | **[Nanako0129/sepia](https://github.com/Nanako0129/sepia)** | ★3984 · Python · MIT · 2026-11 | — | MIT 协议，侧重叙事结构层（而不只是换词）的跨端去 AI 味写作技能 — *来源：3.9k 星代号 sepia（原生适配 Claude Code / Codex / Antigravity），由双通道命中* (`awesome_list, gh_repo_subtask`) |
| 🧩 局部模块 | **[brycewang-stanford/Awesome-Journal-Skills](https://github.com/brycewang-stanford/Awesome-Journal-Skills)** | ★1474 · Stata · MIT · 2026-11 | — | MIT 协议，工业级多期刊文风包组织结构与验收测试（.maintenance/ACCEPTANCE-*.md）参考 — *来源：1.4k 星按 200+ 顶刊（AER/Nature/管理世界/经济研究）组织的学术技能大仓，由 SKILL.md 文风指纹捕获* (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[jianshuo/claude-skills](https://github.com/jianshuo/claude-skills)** | ★147 · JavaScript · MIT · 2026-11 | `wangjianshuo-perspective/` | MIT 协议，展示如何将个人博客思想体系与语感蒸馏为可执行 SKILL.md + references + scripts — *来源：综合个人技能合集，作者观点与笔触蒸馏藏在 wangjianshuo-perspective 子目录* (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[taxueseek/plainspoken-writing](https://github.com/taxueseek/plainspoken-writing)** | ★78 · Python · MIT · 2026-11 | `core/detector.py`, `core/concentration.py` | MIT 协议，将去 AI 味规则工程化为 Python 检测器 + YAML 阈值配置 + 版本化 JSON 评测基线 — *来源：78 星中文白描写作仓，由中文 search_web 命中* (`host_search_web`) |
| 🧩 局部模块 | **[zizhanovo/doubaoya-community](https://github.com/zizhanovo/doubaoya-community)** | ★14 · JavaScript · NOASSERTION · 2026-10 · [⚠️无开源协议·仅限借鉴思路] | `evals/baseline.json` | 含「创作DNA：定位问诊+文风蒸馏」、违禁词检测及 evals/baseline.json 基线评测 — *来源：14 星中文自媒体社区技能库，文风蒸馏藏在创作 DNA 子模块由分片 2 捞出* (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[Aaron-Bushnell/humanizer](https://github.com/Aaron-Bushnell/humanizer)** | ★10 · Python · MIT · 2026-07 | `token_analyzer.py`, `clause_align.py`, `benchmark_runner.py` | MIT 协议，基于 ICML 2025 token 概率研究：含中英文模式库、5 种声音档案及完整定量评测器 — *来源：10 星硬核科研版 humanizer，易被同名高星仓淹没，由分片 1 捞出* (`gh_repo_direct`) |
| 🧩 局部模块 | **[arndvs/comedian-voices](https://github.com/arndvs/comedian-voices)** | ★0 · ? · MIT · 2026-08 · [🌱0星冷门] | — | MIT 协议，voiceprint 蒸馏出的实战成品示例：提取脱口秀演员的结构手法、修辞节奏与反模式禁区 — *来源：0 星，通过 arndvs/voiceprint 的 README 链接二跳捕获* (`snowball_readme_link`) |
| 🔄 跨界同构 | **[alchaincyf/nuwa-skill](https://github.com/alchaincyf/nuwa-skill)** | ★39289 · Python · MIT · 2026-11 | `SKILL.md` | 【现象级跨界参考】MIT 协议，专门从人物公开著述/访谈中蒸馏「表达 DNA + 心智模型 + 决策启发式」并封装为可复用 SKILL.md — *来源：3.9 万星神话代号 nuwa-skill（女娲），完全不含 writing-style/文风 仓库名，仅靠 XTmingyue/wenfeng-skill 的 README 引用链二跳捕获！* (`snowball_readme_link`) |
| 🔄 跨界同构 | **[K-Dense-AI/mimeo](https://github.com/K-Dense-AI/mimeo)** | ★293 · Python · MIT · 2026-09 | `prompts/extract.md`, `prompts/cluster.md`, `prompts/critique.md`, `prompts/revision.md` | 【极强工程范式】MIT 协议，完整实现「文章/访谈摄取 -> 原文引证核验 -> 聚类合成 SKILL.md -> 0~10 分对抗批判与修订闭环」 — *来源：293 星代号 mimeo（油印机），定位为蒸馏技术专家为 SKILL.md，仅在二跳作者 Star 长尾分片 2 被救回！* (`snowball_author_stars`) |
| 🔄 跨界同构 | **[XTmingyue/harnessNovel](https://github.com/XTmingyue/harnessNovel)** | ★209 · Python · GPL-3.0 · 2026-08 · [⚖️GPL-3.0强传染协议] | `training/reference_analyzer.py`, `core/adaptation.py` | GPL-3.0，采用「拆书分析（reference_analyzer.py）+ 风格适配仿写（adaptation.py）」解决长篇写作缺乏特色与 AI 味重问题 — *来源：209 星网文连载 Agent，通过 wenfeng-skill 作者立项窗 Star 二跳捕获* (`snowball_author_stars`) |
| 🔄 跨界同构 | **[zy-zmc/tianming-skill](https://github.com/zy-zmc/tianming-skill)** | ★161 · PowerShell · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | `aesthetic/style-genesis.md`, `scripts/conflict-score.py` | 含 style-genesis.md 风格创生、ai-signature-blacklist.md 黑名单与 conflict-score.py 规则冲突检测 — *来源：中文小说写作技能生态且主语言标为 PowerShell，由分片 3 挖出* (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[ceetity/her-skill](https://github.com/ceetity/her-skill)** | ★97 · Python · MIT · 2026-04 | `skill_writer.py`, `anti_ai_rules.md` | MIT 协议，skill_writer.py 自动解析历史聊天语料并生成 SKILL.md + anti_ai_rules.md + phrase_blacklist.md — *来源：97 星情感对话人设项目（跨界），底层实际是聊天语料蒸馏器，由分片 2 挖出* (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[LI-Meng420/sociology_writing_skill](https://github.com/LI-Meng420/sociology_writing_skill)** | ★8 · Python · MIT · 2026-07 | `journal_profiles/shxyj.json`, `references/exemplar_sentences.md` | MIT 协议，把目标中文顶刊风格蒸馏为 JSON 档案 + 范例句库 + Python 覆盖度校验器，结构极规范 — *来源：8 星中文社会学期刊写作技能，由分片 4 跨界捞出* (`gh_code_fingerprint`) |

### 子任务 `st3`：去 AI 味与风格保真质检（Anti-AI / Deslop & Humanizer）
> 检测并清除 AI 写作腔调（套话、过渡词、结构刻板），校验输出是否忠于目标作者文风

| 角色 | 仓库 | 状态 / 排雷标 | 重点路径 / 本地检出 | 具体参考价值 & 捕获来源 |
| :--- | :--- | :--- | :--- | :--- |
| 🧩 局部模块 | **[blader/humanizer](https://github.com/blader/humanizer)** | ★74843 · Python · MIT · 2026-11 | `SKILL.md` | MIT 协议，基于维基百科 AI 写作特征清扫 24 类 AI 腔，含基础声音匹配指令，是整个 humanizer 生态的上游基线 — *来源：74.8k 星去 AI 味生态鼻祖，三路高共振排第一* (`awesome_list, gh_repo_subtask, host_search_web, snowball_readme_link`) |
| 🧩 局部模块 | **[AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer)** | ★6664 · ? · NOASSERTION · 2026-07 · [⚠️无开源协议·仅限借鉴思路] | `SKILL.md`, `examples/before-after.md` | 科研论文与基金标书（NSF/NIH）去 AI 味标杆：强调去套话同时严守证据绑定与学术语调 — *来源：6.6k 星无标准 SPDX 协议，由双通道命中* (`gh_repo_subtask, host_search_web`) |
| 🧩 局部模块 | **[Nanako0129/sepia](https://github.com/Nanako0129/sepia)** | ★3984 · Python · MIT · 2026-11 | — | MIT 协议，侧重叙事结构层（而不只是换词）的跨端去 AI 味写作技能 — *来源：3.9k 星代号 sepia（原生适配 Claude Code / Codex / Antigravity），由双通道命中* (`awesome_list, gh_repo_subtask`) |
| 🧩 局部模块 | **[harshaneel/humanize](https://github.com/harshaneel/humanize)** | ★652 · HTML · MIT · 2026-09 | `plugins/humanize/` | MIT 协议，基于 50+ 篇 2024–2026 同行评审论文构建的 9 杠杆静态去 AI 味双技能包，附带完整测试场景 — *来源：652 星，仅在二跳通过 starrybodies（reword 作者）立项调研窗 Star 回溯捕获！* (`snowball_author_stars`) |
| 🧩 局部模块 | **[stephenturner/skill-deslop](https://github.com/stephenturner/skill-deslop)** | ★450 · ? · MIT · 2026-03 | — | MIT 协议科研去 AI 味标杆，按例句/短语/结构/套路四维拆解并允许合理的科研被动语态 — *来源：450 星用词 deslop 而非 humanizer，由社区推荐与分片 2 命中* (`host_search_web`) |
| 🧩 局部模块 | **[Hyacehila/humanizer-zh-next](https://github.com/Hyacehila/humanizer-zh-next)** | ★266 · Python · MIT · 2026-10 | `SKILL.md`, `tests/behavior-cases.json` | MIT 协议，融合 blader/humanizer 与 op7418/Humanizer-zh，亮点是配备 behavior-cases.json 行为测试用例与学术/商业分场景参考 — *来源：266 星中文增强版，藏在头部第 85 位* (`gh_repo_subtask`) |
| 🧩 局部模块 | **[taxueseek/plainspoken-writing](https://github.com/taxueseek/plainspoken-writing)** | ★78 · Python · MIT · 2026-11 | `core/detector.py`, `core/concentration.py` | MIT 协议，将去 AI 味规则工程化为 Python 检测器 + YAML 阈值配置 + 版本化 JSON 评测基线 — *来源：78 星中文白描写作仓，由中文 search_web 命中* (`host_search_web`) |
| 🧩 局部模块 | **[zizhanovo/doubaoya-community](https://github.com/zizhanovo/doubaoya-community)** | ★14 · JavaScript · NOASSERTION · 2026-10 · [⚠️无开源协议·仅限借鉴思路] | `evals/baseline.json` | 含「创作DNA：定位问诊+文风蒸馏」、违禁词检测及 evals/baseline.json 基线评测 — *来源：14 星中文自媒体社区技能库，文风蒸馏藏在创作 DNA 子模块由分片 2 捞出* (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[YuliangXiu/de-ai-router](https://github.com/YuliangXiu/de-ai-router)** | ★12 · Python · MIT · 2026-11 | `SKILL.md`, `skills/` | MIT 协议，把 humanizer-zh / qu-ai-wei / deslop / unslop 等 11 个流派收于一处按场景路由，极佳横向对照样本 — *来源：12 星路由器技能，打包集成 11 个主流中英去 AI 味 Skill* (`gh_repo_subtask`) |
| 🧩 局部模块 | **[Aaron-Bushnell/humanizer](https://github.com/Aaron-Bushnell/humanizer)** | ★10 · Python · MIT · 2026-07 | `token_analyzer.py`, `clause_align.py`, `benchmark_runner.py` | MIT 协议，基于 ICML 2025 token 概率研究：含中英文模式库、5 种声音档案及完整定量评测器 — *来源：10 星硬核科研版 humanizer，易被同名高星仓淹没，由分片 1 捞出* (`gh_repo_direct`) |
| 🔄 跨界同构 | **[K-Dense-AI/mimeo](https://github.com/K-Dense-AI/mimeo)** | ★293 · Python · MIT · 2026-09 | `prompts/extract.md`, `prompts/cluster.md`, `prompts/critique.md`, `prompts/revision.md` | 【极强工程范式】MIT 协议，完整实现「文章/访谈摄取 -> 原文引证核验 -> 聚类合成 SKILL.md -> 0~10 分对抗批判与修订闭环」 — *来源：293 星代号 mimeo（油印机），定位为蒸馏技术专家为 SKILL.md，仅在二跳作者 Star 长尾分片 2 被救回！* (`snowball_author_stars`) |
| 🔄 跨界同构 | **[XTmingyue/harnessNovel](https://github.com/XTmingyue/harnessNovel)** | ★209 · Python · GPL-3.0 · 2026-08 · [⚖️GPL-3.0强传染协议] | `training/reference_analyzer.py`, `core/adaptation.py` | GPL-3.0，采用「拆书分析（reference_analyzer.py）+ 风格适配仿写（adaptation.py）」解决长篇写作缺乏特色与 AI 味重问题 — *来源：209 星网文连载 Agent，通过 wenfeng-skill 作者立项窗 Star 二跳捕获* (`snowball_author_stars`) |
| 🔄 跨界同构 | **[zy-zmc/tianming-skill](https://github.com/zy-zmc/tianming-skill)** | ★161 · PowerShell · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | `aesthetic/style-genesis.md`, `scripts/conflict-score.py` | 含 style-genesis.md 风格创生、ai-signature-blacklist.md 黑名单与 conflict-score.py 规则冲突检测 — *来源：中文小说写作技能生态且主语言标为 PowerShell，由分片 3 挖出* (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[ceetity/her-skill](https://github.com/ceetity/her-skill)** | ★97 · Python · MIT · 2026-04 | `skill_writer.py`, `anti_ai_rules.md` | MIT 协议，skill_writer.py 自动解析历史聊天语料并生成 SKILL.md + anti_ai_rules.md + phrase_blacklist.md — *来源：97 星情感对话人设项目（跨界），底层实际是聊天语料蒸馏器，由分片 2 挖出* (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[LI-Meng420/sociology_writing_skill](https://github.com/LI-Meng420/sociology_writing_skill)** | ★8 · Python · MIT · 2026-07 | `journal_profiles/shxyj.json`, `references/exemplar_sentences.md` | MIT 协议，把目标中文顶刊风格蒸馏为 JSON 档案 + 范例句库 + Python 覆盖度校验器，结构极规范 — *来源：8 星中文社会学期刊写作技能，由分片 4 跨界捞出* (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[seyedehsanhadi/sloptrim](https://github.com/seyedehsanhadi/sloptrim)** | ★438 · Python · Apache-2.0 · 2026-11 | — | Apache-2.0 协议，零网络零依赖对 Agent 输出的每篇文稿做确定性 AI-slop 打分并附 Claude Code 插件 — *来源：438 星无模型纯标准库 Python AI 味评分器，由跨界查询命中* (`gh_repo_cross`) |
| 🧱 现成积木 | **[yanstd888/humanizer-lint](https://github.com/yanstd888/humanizer-lint)** | ★117 · JavaScript · MIT · 2026-11 | `SKILL.md` | MIT 协议，零依赖本地扫描套话、平直句长节奏与重复用词，可给文风 Skill 当确定性门禁 — *来源：117 星零依赖文体 Linter，由 npm 与 SKILL.md 代码指纹双路共振排第 2* (`gh_code_fingerprint, pkg_npm`) |
| 🧱 现成积木 | **[chadboyda/proseweave](https://github.com/chadboyda/proseweave)** | ★0 · Python · MIT · 2026-11 · [🌱0星冷门] | `proseweave/` | MIT 协议纯 Python 文本连贯性（cohesion）、可读性与句式节奏（cadence）量化计算库，可直接用作蒸馏保真度引擎 — *来源：0 星纯 Python 文本节奏库，通过 chadboyda/writing-style 的 README 引用链二跳捕获* (`snowball_readme_link`) |

### 子任务 `st4`：定量文体学与风格特征评测（Quantitative Stylometry & Eval）
> 利用统计特征（句长方差、词频、可读性、连接词密度、n-gram）量化分析文风并验证蒸馏保真度

| 角色 | 仓库 | 状态 / 排雷标 | 重点路径 / 本地检出 | 具体参考价值 & 捕获来源 |
| :--- | :--- | :--- | :--- | :--- |
| 🧩 局部模块 | **[harshaneel/humanize](https://github.com/harshaneel/humanize)** | ★652 · HTML · MIT · 2026-09 | `plugins/humanize/` | MIT 协议，基于 50+ 篇 2024–2026 同行评审论文构建的 9 杠杆静态去 AI 味双技能包，附带完整测试场景 — *来源：652 星，仅在二跳通过 starrybodies（reword 作者）立项调研窗 Star 回溯捕获！* (`snowball_author_stars`) |
| 🧩 局部模块 | **[taxueseek/plainspoken-writing](https://github.com/taxueseek/plainspoken-writing)** | ★78 · Python · MIT · 2026-11 | `core/detector.py`, `core/concentration.py` | MIT 协议，将去 AI 味规则工程化为 Python 检测器 + YAML 阈值配置 + 版本化 JSON 评测基线 — *来源：78 星中文白描写作仓，由中文 search_web 命中* (`host_search_web`) |
| 🧩 局部模块 | **[Aaron-Bushnell/humanizer](https://github.com/Aaron-Bushnell/humanizer)** | ★10 · Python · MIT · 2026-07 | `token_analyzer.py`, `clause_align.py`, `benchmark_runner.py` | MIT 协议，基于 ICML 2025 token 概率研究：含中英文模式库、5 种声音档案及完整定量评测器 — *来源：10 星硬核科研版 humanizer，易被同名高星仓淹没，由分片 1 捞出* (`gh_repo_direct`) |
| 🔄 跨界同构 | **[zy-zmc/tianming-skill](https://github.com/zy-zmc/tianming-skill)** | ★161 · PowerShell · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | `aesthetic/style-genesis.md`, `scripts/conflict-score.py` | 含 style-genesis.md 风格创生、ai-signature-blacklist.md 黑名单与 conflict-score.py 规则冲突检测 — *来源：中文小说写作技能生态且主语言标为 PowerShell，由分片 3 挖出* (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[LI-Meng420/sociology_writing_skill](https://github.com/LI-Meng420/sociology_writing_skill)** | ★8 · Python · MIT · 2026-07 | `journal_profiles/shxyj.json`, `references/exemplar_sentences.md` | MIT 协议，把目标中文顶刊风格蒸馏为 JSON 档案 + 范例句库 + Python 覆盖度校验器，结构极规范 — *来源：8 星中文社会学期刊写作技能，由分片 4 跨界捞出* (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[seyedehsanhadi/sloptrim](https://github.com/seyedehsanhadi/sloptrim)** | ★438 · Python · Apache-2.0 · 2026-11 | — | Apache-2.0 协议，零网络零依赖对 Agent 输出的每篇文稿做确定性 AI-slop 打分并附 Claude Code 插件 — *来源：438 星无模型纯标准库 Python AI 味评分器，由跨界查询命中* (`gh_repo_cross`) |
| 🧱 现成积木 | **[yanstd888/humanizer-lint](https://github.com/yanstd888/humanizer-lint)** | ★117 · JavaScript · MIT · 2026-11 | `SKILL.md` | MIT 协议，零依赖本地扫描套话、平直句长节奏与重复用词，可给文风 Skill 当确定性门禁 — *来源：117 星零依赖文体 Linter，由 npm 与 SKILL.md 代码指纹双路共振排第 2* (`gh_code_fingerprint, pkg_npm`) |
| 🧱 现成积木 | **[paperfoot/stylometry-cli](https://github.com/paperfoot/stylometry-cli)** | ★1 · Rust · MIT · 2026-11 | `src/engine/`, `eval/` | MIT 协议纯 Rust 本地 Burrows/Cosine Delta 作者身份验证 CLI，Agent 友好，可直接作为文风蒸馏保真度验收尺 — *来源：1 星 Rust CLI，仅靠 crates.io 反向寻仓捕获* (`pkg_crates`) |
| 🧱 现成积木 | **[chadboyda/proseweave](https://github.com/chadboyda/proseweave)** | ★0 · Python · MIT · 2026-11 · [🌱0星冷门] | `proseweave/` | MIT 协议纯 Python 文本连贯性（cohesion）、可读性与句式节奏（cadence）量化计算库，可直接用作蒸馏保真度引擎 — *来源：0 星纯 Python 文本节奏库，通过 chadboyda/writing-style 的 README 引用链二跳捕获* (`snowball_readme_link`) |
| 🧱 现成积木 | **[lambdalisue/kuchiyose](https://github.com/lambdalisue/kuchiyose)** | ★0 · Rust · MIT · 2026-11 · [🌱0星冷门] | — | Rust 定量文体学指标 crate（kuchiyose-metrics）+ 语域基线 + Claude 插件架构参考 — *来源：0 星日文代号 kuchiyose（口寄せ），由长尾分片 1 捞出* (`pkg_crates`) |
| 🧱 现成积木 | **[mdbecker/style_fingerprint](https://github.com/mdbecker/style_fingerprint)** | ★0 · Python · NoLicense · 2026-10 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | `style_fingerprint/`, `scripts/benchmark_style.py`, `scripts/curate_ai_negatives.py` | 【定量评测宝藏】本地作者归属向量 + 文体学特征 + 字符 n-gram + AI 负样本对照集（含 Christopher Olah/Jay Alammar 对照）与可复现 HTML 评估报告 — *来源：0 星无协议定量验证库，藏在头部第 61 位* (`gh_repo_subtask`) |
| 🧱 现成积木 | **[ziyaad-mallick/ghostwriter](https://github.com/ziyaad-mallick/ghostwriter)** | ★0 · Python · MIT · 2026-07 · [🌱0星冷门] | `ghostwriter/fingerprint.py`, `ghostwriter/scorer.py` | MIT 协议，完全不用大模型即可计算个人文本指纹并对新文稿打“像不像你”的客观分 — *来源：0 星无 LLM 统计版文风分析器* (`gh_repo_subtask`) |

## 三、 📊 召回通道贡献与增量深挖审计

| 召回通道 | 捕获独立仓库数 | 最终入选高价值参考数 |
| :--- | :---: | :---: |
| `awesome_list` | 220 | 4 |
| `snowball_author_stars` | 209 | 3 |
| `pkg_npm` | 66 | 2 |
| `gh_repo_subtask` | 64 | 10 |
| `gh_code_fingerprint` | 62 | 10 |
| `pkg_crates` | 51 | 2 |
| `pkg_go` | 43 | 0 |
| `gh_repo_cross` | 41 | 1 |
| `gh_repo_direct` | 34 | 18 |
| `gh_issues` | 29 | 0 |
| `gh_issues_mention` | 27 | 0 |
| `host_search_web` | 21 | 10 |
| `hf_papers` | 18 | 0 |
| `arxiv_paper` | 16 | 0 |
| `hn_story` | 9 | 0 |
| `pkg_pypi` | 5 | 0 |
| `snowball_readme_link` | 5 | 4 |
| `snowball_active_fork` | 3 | 0 |

- **硬红线剔除明细**：`unavailable`: 14, `empty_shell`: 2
- **增量定向追击指令**：如需排除已审阅仓库、以特定种子继续深挖某一子任务，可运行：
  ```bash
  gh-ref pursue --session style01 --subtask st1 --seeds owner/repo
  ```
