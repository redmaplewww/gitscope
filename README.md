# `GitScope` — High-Recall GitHub Open-Source Reference Retriever

面向宿主 AI Agent 的高完整性 GitHub 开源参考检索工具链（**Python `uv + asyncio` CLI 核心 + `SKILL.md` 主编排 + `run_workflow` 一键工作流 + 离线编辑部风格 HTML 选型简报 + 可选薄层 MCP**）。

专门解决传统 GitHub 搜索漏掉 **代号/玩梗命名仓库**、**0 字节 README 硬核代码仓**、**大型单仓局部子目录**、**0 星/老旧/无协议宝藏仓** 与 **跨界同构参考方案** 的顽疾。

## 核心特性

- **七路异构召回（零付费 Key 满血运行）**：自动复用本机 `gh auth token`，覆盖 GitHub 星标/时间分片搜索、Awesome List 递归抓取、标题限定 Issues 竞品挖掘、Sourcegraph + GitHub Code 指纹穿透、npm/PyPI/crates.io/pkg.go.dev 词法门控检索、HN 社区链接与 ArXiv/HuggingFace 论文代码库，并支持宿主 `search_web` 注入。
- **正交通道族 RRF + 零盲丢无损归档**：按正交发现通道族计算 RRF 共振（防单通道自刷分），硬红线仅剔除空壳/模板/投毒，42 KB 字节硬封顶分片 + `candidates merge-shards` 无损合并全量合格仓（核心精选 + 长尾备查台账）。
- **二跳图谱滚雪球 & 自适应收敛**：沿 README 引用链、作者立项时间窗 Star、贡献者/Forker 公开 GitHub User Lists 与活跃 Fork 扩图，并自动收割陌生领域术语，迭代至边际增量 `< 5%`。
- **深度源码穿透 & 稀疏检出**：直接拉取递归代码树（将纯 Markdown Agent Skill 的 `SKILL.md` 视为一等源码）与关键源码头，并支持 `git clone --filter=blob:none` 极速局部稀疏检出。
- **反 AI 味离线 HTML 选型简报**：支持 `gitscope report render --format html --picks curated_picks.json`，生成零外链离线单文件 HTML——**第 1 页仅展示 5–10 个紧扣用户检索目的的组合推荐（含为何贴合 / 重点路径 / 诚实注意项）**，其余全量仓归档至子页面（子任务矩阵 / 全量可筛选台账 + 底部稀疏检出命令生成坞 / 召回覆盖审计）。

## 快速开始

```bash
# 1. 全局安装 CLI（推荐，安装后任意目录可直接调用 gitscope，同时保留 gh-ref 兼容别名）
uv tool install --editable .

# 或仅在当前项目环境运行
uv sync --extra dev

# 2. 检查本机 GitHub 认证与可选外部源状态
gitscope status

# 3. 运行回归测试（19 项）
uv run pytest -v

# 4. 启动可选薄层 MCP Server（stdio）
gitscope mcp
```

## 与 AI Agent 集成

- **方式一：Skill + Workflow 编排（推荐）**
  将 [skill/gitscope/SKILL.md](skill/gitscope/SKILL.md) 与 [workflows/gh_ref_workflow.py](workflows/gh_ref_workflow.py) 安装至 Agent 技能目录（如 `~/.gemini/config/skills/gitscope/`）。宿主 Agent 会自动完成四维查询拆解、并行多路召回、分片评审、无损合并、滚雪球收敛、5–10 仓目标策展与离线 HTML/Markdown 双格式简报渲染。
- **方式二：纯 MCP 客户端**
  注册命令：`gitscope mcp`（或 `uv run --project /path/to/gitscope gitscope mcp`）。

## 常用 CLI 工作流

```bash
# 初始化会话并执行多路召回
gitscope session init --session-id demo --goal "你的目标工作描述"
gitscope recall run --session demo --plan plan.json --round 1

# 导出 42KB 字节安全分片卡片并无损合并评审结果
gitscope candidates shard --session demo --head-size 60 --shard-size 65
gitscope candidates merge-shards --session demo --input ./verdicts_r1 --round 1

# 二跳滚雪球与收敛检查
gitscope snowball run --session demo
gitscope convergence check --session demo --threshold 0.05

# 深度源码体检、策展摘要与离线 HTML 简报渲染
gitscope inspect deep --repos owner/repo1,owner/repo2 --output deep.json
gitscope report curator-pack --session demo --output curator_pack.json
gitscope report render --session demo --format both --picks curated_picks.json --output reference_report.html
```

## 架构文档与真实样例

- 完整设计规格见 [DESIGN.md](DESIGN.md)
- 真实端到端样例（504 仓「文风蒸馏 Skill」全景检索）：[examples/style_distillation_skills_v2_report.html](examples/style_distillation_skills_v2_report.html) / [examples/style_distillation_skills_v2_map.md](examples/style_distillation_skills_v2_map.md)
