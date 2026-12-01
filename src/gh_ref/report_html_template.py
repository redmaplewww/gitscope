"""Offline, self-contained HTML/CSS/JS template for GitScope reports.

Design notes
------------
- Document-first layout: a typeset research brief, not a dashboard. One reading column
  (max 1120px), generous whitespace, hairline rules instead of boxes-in-boxes.
- Neutral zinc palette, near-black ink for selected states, one blue reserved for links.
  Colour appears only where it encodes data (layer distribution, language dots, risk).
- System sans for prose; monospace only for repo identifiers, paths and numbers.
- Picks render as two-column editorial rows (identity | rationale) so each repo can be
  scanned left-to-right; an optional card grid is kept as a layout toggle.
- Zero network requests, zero emojis, zero gradients.
"""

from __future__ import annotations

HTML_TEMPLATE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>__PAGE_TITLE__</title>
<style>
  :root {
    --bg: #FFFFFF;
    --bg-subtle: #F7F7F8;
    --bg-muted: #EFEFF1;
    --line: #E7E7EA;
    --line-strong: #D4D4D8;
    --ink: #18181B;
    --ink-2: #52525B;
    --ink-3: #8A8A93;
    --link: #2552C4;
    --sel: #18181B;
    --risk-ink: #9A4A0B;
    --risk-bg: #FDF4E7;
    --ok-ink: #1F6F5C;
    --ok-bg: #E9F5F1;
    --uniq-ink: #4B4FA8;
    --uniq-bg: #EEEFFA;
    --radius: 8px;
    --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei UI", "Microsoft YaHei", sans-serif;
    --mono: "JetBrains Mono", "SF Mono", "Cascadia Mono", "Consolas", "Menlo", monospace;
  }

  * { box-sizing: border-box; }
  html { -webkit-text-size-adjust: 100%; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: var(--sans);
    font-size: 14px;
    line-height: 1.6;
    -webkit-font-smoothing: antialiased;
    font-variant-numeric: tabular-nums;
  }
  a { color: var(--link); text-decoration: none; }
  a:hover { text-decoration: underline; text-underline-offset: 2px; }
  button { font: inherit; color: inherit; }
  :focus-visible { outline: 2px solid var(--link); outline-offset: 2px; border-radius: 4px; }

  .wrap { max-width: 1120px; margin: 0 auto; padding: 0 32px; }

  /* ---------- Document header ---------- */
  .doc-head { padding: 36px 0 22px; }
  .eyebrow {
    display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
    font-size: 12.5px; color: var(--ink-3);
  }
  .eyebrow .brand { color: var(--ink); font-weight: 600; letter-spacing: -0.01em; }
  .eyebrow .sep { color: var(--line-strong); }
  .eyebrow .mono { font-family: var(--mono); font-size: 12px; }
  .doc-title {
    margin: 10px 0 0;
    font-size: 26px; line-height: 1.3; font-weight: 650; letter-spacing: -0.02em;
    max-width: 880px;
  }
  .stats {
    display: flex; flex-wrap: wrap; gap: 10px 28px;
    margin-top: 18px; padding-top: 16px; border-top: 1px solid var(--line);
  }
  .stat { display: flex; flex-direction: column; gap: 1px; }
  .stat-v { font-family: var(--mono); font-size: 20px; font-weight: 600; letter-spacing: -0.02em; line-height: 1.25; }
  .stat-v small { font-size: 12px; font-weight: 500; color: var(--ink-3); margin-left: 4px; letter-spacing: 0; }
  .stat-k { font-size: 12px; color: var(--ink-3); }

  /* ---------- Tab bar ---------- */
  .tabbar {
    position: sticky; top: 0; z-index: 30;
    background: rgba(255, 255, 255, 0.94);
    backdrop-filter: saturate(160%) blur(10px);
    -webkit-backdrop-filter: saturate(160%) blur(10px);
    border-bottom: 1px solid var(--line);
  }
  .nav-tabs { display: flex; gap: 26px; list-style: none; margin: 0; padding: 0; overflow-x: auto; overflow-y: hidden; scrollbar-width: none; }
  .nav-tabs::-webkit-scrollbar { display: none; }
  .nav-tab {
    position: relative; display: inline-flex; align-items: center; gap: 7px;
    padding: 13px 0 12px; border: 0; background: none; cursor: pointer;
    font-size: 14px; font-weight: 500; color: var(--ink-3); white-space: nowrap;
  }
  .nav-tab:hover { color: var(--ink); }
  .nav-tab.active { color: var(--ink); font-weight: 600; }
  .nav-tab.active::after {
    content: ""; position: absolute; left: 0; right: 0; bottom: -1px; height: 2px; background: var(--sel);
  }
  .tab-count { font-family: var(--mono); font-size: 11.5px; color: var(--ink-3); font-weight: 500; }

  main.wrap { padding-top: 28px; padding-bottom: 120px; }

  /* ---------- Blocks ---------- */
  .block { margin-bottom: 44px; }
  .block-head {
    display: flex; align-items: baseline; justify-content: space-between; gap: 16px; flex-wrap: wrap;
    margin-bottom: 14px;
  }
  .block-title { margin: 0; font-size: 17px; font-weight: 650; letter-spacing: -0.01em; }
  .block-meta { font-size: 13px; color: var(--ink-3); }
  .block-head-l { display: flex; align-items: baseline; gap: 12px; flex-wrap: wrap; }

  /* Strategy note */
  .lede {
    max-width: 860px; margin: 0; font-size: 15px; line-height: 1.75; color: var(--ink-2);
  }
  .lede.clamped {
    display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden;
  }
  .lede-label { display: block; font-size: 12.5px; font-weight: 600; color: var(--ink); margin-bottom: 6px; }
  .text-btn {
    border: 0; background: none; padding: 0; cursor: pointer;
    font-size: 13px; font-weight: 500; color: var(--link);
  }
  .text-btn:hover { text-decoration: underline; text-underline-offset: 2px; }

  /* ---------- Landscape ---------- */
  .dist-bar {
    display: flex; gap: 2px; height: 10px; border-radius: 5px; overflow: hidden;
    margin-bottom: 16px; background: var(--bg-muted);
  }
  .dist-seg { height: 100%; min-width: 4px; cursor: pointer; transition: opacity .15s; }
  .dist-bar:hover .dist-seg { opacity: .45; }
  .dist-bar .dist-seg:hover { opacity: 1; }
  .layer-grid { border-top: 1px solid var(--line); }
  .layer {
    display: grid; grid-template-columns: 10px minmax(0, 250px) 92px minmax(0, 1fr) 16px; gap: 16px; align-items: start;
    width: 100%; text-align: left; cursor: pointer;
    padding: 14px 8px; background: var(--bg); border: 0; border-bottom: 1px solid var(--line);
    transition: background .15s;
  }
  .layer:hover { background: var(--bg-subtle); }
  .layer-arrow { color: var(--ink-3); font-size: 13px; padding-top: 1px; }
  .layer:hover .layer-arrow { color: var(--ink); }
  .swatch { width: 10px; height: 10px; border-radius: 3px; margin-top: 5px; }
  .layer-head { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; }
  .layer-name { font-size: 14px; font-weight: 600; line-height: 1.45; }
  .layer-count { font-family: var(--mono); font-size: 13px; font-weight: 600; white-space: nowrap; }
  .layer-count span { color: var(--ink-3); font-weight: 400; margin-left: 2px; font-family: var(--sans); font-size: 12px; }
  .layer-sum {
    margin: 4px 0 0; font-size: 13px; line-height: 1.6; color: var(--ink-2);
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
  }
  .layer-reps {
    margin-top: 8px; font-size: 12px; color: var(--ink-3);
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }
  .layer-reps b { font-weight: 500; color: var(--ink-2); font-family: var(--mono); font-size: 11.5px; }

  /* ---------- Lens switcher ---------- */
  .lens-tabs {
    display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px;
  }
  .lens-btn {
    display: inline-flex; align-items: center; gap: 7px;
    padding: 6px 12px; border-radius: 999px; cursor: pointer;
    border: 1px solid var(--line); background: var(--bg);
    font-size: 13px; font-weight: 500; color: var(--ink-2);
    transition: background .15s, border-color .15s, color .15s;
  }
  .lens-btn:hover { border-color: var(--line-strong); color: var(--ink); }
  .lens-btn.active { background: var(--sel); border-color: var(--sel); color: #FFFFFF; }
  .lens-cnt { font-family: var(--mono); font-size: 11.5px; opacity: .6; }
  .lens-btn.active .lens-cnt { opacity: .75; }

  .lens-meta-bar {
    display: flex; flex-wrap: wrap; gap: 4px 12px; align-items: baseline;
    margin-bottom: 18px; font-size: 13px; color: var(--ink-2); max-width: 900px;
  }
  .lens-algo { font-size: 12.5px; font-weight: 600; color: var(--ink); }

  .seg {
    display: inline-flex; padding: 2px; border-radius: 7px; background: var(--bg-muted);
  }
  .seg button {
    border: 0; background: none; cursor: pointer; padding: 4px 11px; border-radius: 5px;
    font-size: 12.5px; color: var(--ink-3);
  }
  .seg button.active { background: var(--bg); color: var(--ink); font-weight: 600; box-shadow: 0 1px 2px rgba(0,0,0,.08); }

  /* ---------- Pick rows ---------- */
  .pick-list { border-top: 1px solid var(--line); }
  .pick {
    display: grid; grid-template-columns: minmax(0, 340px) minmax(0, 1fr); gap: 32px;
    padding: 22px 0; border-bottom: 1px solid var(--line);
  }
  .pick.is-selected { background: var(--bg-subtle); box-shadow: inset 3px 0 0 var(--sel); padding-left: 16px; }
  .pick-side { display: grid; grid-template-columns: 30px minmax(0, 1fr); gap: 4px; align-content: start; }
  .pick-idx { font-family: var(--mono); font-size: 13px; color: var(--ink-3); padding-top: 2px; }
  .pick-repo { display: inline; font-family: var(--mono); font-size: 15px; line-height: 1.45; word-break: break-word; color: var(--ink); }
  .pick-repo .owner { color: var(--ink-3); }
  .pick-repo .name { font-weight: 650; }
  .pick-repo:hover { text-decoration: none; }
  .pick-repo:hover .name { color: var(--link); text-decoration: underline; text-underline-offset: 3px; }
  .facts {
    display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px;
    margin-top: 6px; font-size: 12.5px; color: var(--ink-2);
  }
  .facts .mono { font-family: var(--mono); font-size: 12px; }
  .lang { display: inline-flex; align-items: center; gap: 5px; }
  .lang i { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
  .tags { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
  .tag {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 1px 8px; border-radius: 4px; font-size: 12px; line-height: 1.6;
    background: var(--bg-muted); color: var(--ink-2);
  }
  .tag.ok { background: var(--ok-bg); color: var(--ok-ink); }
  .tag.uniq { background: var(--uniq-bg); color: var(--uniq-ink); }
  .tag.risk { background: var(--risk-bg); color: var(--risk-ink); }
  .select-row { margin-top: 12px; }
  .chk { display: inline-flex; align-items: center; gap: 7px; cursor: pointer; font-size: 12.5px; color: var(--ink-3); user-select: none; }
  .chk:hover { color: var(--ink); }
  .chk input { width: 14px; height: 14px; margin: 0; accent-color: var(--sel); cursor: pointer; }

  .pick-body { min-width: 0; }
  .pick-slot { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 10px; margin-bottom: 6px; }
  .slot-label { font-size: 13px; font-weight: 600; color: var(--ink); }
  .rank-sig { font-size: 12px; color: var(--ink-3); }
  .pick-fit { margin: 0; font-size: 14.5px; line-height: 1.72; color: var(--ink); }
  .pick-dl { display: grid; grid-template-columns: 56px minmax(0, 1fr); gap: 8px 12px; margin: 14px 0 0; font-size: 13px; }
  .pick-dl dt { color: var(--ink-3); padding-top: 1px; }
  .pick-dl dd { margin: 0; color: var(--ink-2); line-height: 1.6; min-width: 0; }
  .paths { display: flex; flex-wrap: wrap; gap: 4px 6px; }
  .path { font-family: var(--mono); font-size: 12px; color: var(--ink-2); background: var(--bg-subtle); border: 1px solid var(--line); border-radius: 4px; padding: 0 6px; word-break: break-all; }

  /* Card grid layout variant */
  .pick-list.as-grid { border-top: 0; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
  .pick-list.as-grid .pick {
    grid-template-columns: 1fr; gap: 14px; padding: 18px 20px;
    border: 1px solid var(--line); border-radius: var(--radius);
  }
  .pick-list.as-grid .pick.is-selected { padding-left: 20px; border-color: var(--sel); box-shadow: none; }

  .picks-foot {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px 20px;
    margin-top: 22px; padding: 14px 18px; background: var(--bg-subtle); border-radius: var(--radius);
    font-size: 13.5px; color: var(--ink-2);
  }
  .picks-foot .actions { display: flex; flex-wrap: wrap; gap: 8px; }
  .btn {
    display: inline-flex; align-items: center; gap: 6px; cursor: pointer;
    padding: 6px 12px; border-radius: 6px; font-size: 13px; font-weight: 500;
    border: 1px solid var(--line-strong); background: var(--bg); color: var(--ink);
    transition: background .15s, border-color .15s;
  }
  .btn:hover { background: var(--bg-muted); }

  /* ---------- Filter chips / toolbars ---------- */
  .chip-row { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 20px; }
  .chip {
    padding: 5px 12px; border-radius: 999px; cursor: pointer;
    border: 1px solid var(--line); background: var(--bg);
    font-size: 13px; color: var(--ink-2);
  }
  .chip:hover { border-color: var(--line-strong); color: var(--ink); }
  .chip.active { background: var(--sel); border-color: var(--sel); color: #FFFFFF; }
  .chip .n { font-family: var(--mono); font-size: 11.5px; opacity: .6; margin-left: 4px; }

  .toolbar { display: flex; flex-direction: column; gap: 12px; margin-bottom: 16px; }
  .toolbar-row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
  .search {
    position: relative; flex: 1 1 280px; min-width: 220px;
  }
  .search svg { position: absolute; left: 11px; top: 50%; transform: translateY(-50%); color: var(--ink-3); pointer-events: none; }
  .search-input {
    width: 100%; height: 36px; padding: 0 12px 0 34px;
    border: 1px solid var(--line-strong); border-radius: 7px; background: var(--bg);
    font: inherit; font-size: 13.5px; color: var(--ink);
  }
  .search-input:focus { outline: none; border-color: var(--ink); box-shadow: 0 0 0 3px var(--bg-muted); }
  .select-ctrl {
    height: 36px; padding: 0 8px; border: 1px solid var(--line-strong); border-radius: 7px;
    background: var(--bg);
    font: inherit; font-size: 13px; color: var(--ink); cursor: pointer;
  }
  .select-ctrl:focus { outline: none; border-color: var(--ink); }
  .toggles { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 18px; font-size: 13px; color: var(--ink-2); }
  .match-counter { margin-left: auto; font-family: var(--mono); font-size: 12px; color: var(--ink-3); }

  /* ---------- Tables ---------- */
  .table-wrap { overflow-x: auto; border: 1px solid var(--line); border-radius: var(--radius); }
  table.data-table { width: 100%; border-collapse: collapse; font-size: 13px; }
  .data-table th {
    text-align: left; font-weight: 500; font-size: 12px; color: var(--ink-3);
    padding: 10px 14px; background: var(--bg-subtle); border-bottom: 1px solid var(--line); white-space: nowrap;
  }
  .data-table td { padding: 12px 14px; border-bottom: 1px solid var(--line); vertical-align: top; }
  .data-table tbody tr:last-child td { border-bottom: 0; }
  .data-table tbody tr:hover td { background: #FBFBFC; }
  .td-check { width: 40px; }
  .td-check input { width: 14px; height: 14px; margin: 3px 0 0; accent-color: var(--sel); cursor: pointer; }
  .td-repo { min-width: 260px; max-width: 320px; }
  .td-repo a { font-family: var(--mono); font-size: 13px; color: var(--ink); word-break: break-word; }
  .td-repo a .owner { color: var(--ink-3); }
  .td-repo a .name { font-weight: 600; }
  .td-repo a:hover .name { color: var(--link); text-decoration: underline; }
  .td-role { white-space: nowrap; color: var(--ink-2); }
  .td-meta { white-space: nowrap; color: var(--ink-2); }
  .td-meta .mono { font-family: var(--mono); font-size: 12.5px; color: var(--ink); }
  .td-note { min-width: 300px; color: var(--ink-2); line-height: 1.6; overflow-wrap: anywhere; }
  .sub { display: block; margin-top: 4px; font-size: 12px; color: var(--ink-3); overflow-wrap: anywhere; }
  .sub.mono { font-family: var(--mono); font-size: 11.5px; }
  .td-tags { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 6px; }
  .load-more { display: flex; justify-content: center; gap: 8px; padding: 14px; border-top: 1px solid var(--line); background: var(--bg-subtle); }
  .empty { padding: 40px; text-align: center; color: var(--ink-3); border: 1px dashed var(--line-strong); border-radius: var(--radius); }

  /* Subtask sections */
  .st-section { margin-bottom: 36px; }
  .st-head { display: flex; align-items: baseline; gap: 10px; margin-bottom: 4px; }
  .st-id { font-family: var(--mono); font-size: 12.5px; color: var(--ink-3); }
  .st-title { margin: 0; font-size: 16px; font-weight: 650; }
  .st-desc { margin: 0 0 12px; font-size: 13px; color: var(--ink-2); max-width: 860px; }

  /* Audit */
  .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); border: 1px solid var(--line); border-radius: var(--radius); margin-bottom: 36px; }
  .kpi { padding: 16px 20px; border-right: 1px solid var(--line); }
  .kpi:last-child { border-right: 0; }
  .kpi-v { font-family: var(--mono); font-size: 24px; font-weight: 600; letter-spacing: -0.02em; }
  .kpi-k { font-size: 12.5px; color: var(--ink-3); }
  .prose { margin: 0; font-size: 14px; color: var(--ink-2); max-width: 860px; }
  .bar { display: inline-block; width: 140px; height: 6px; border-radius: 3px; background: var(--bg-muted); vertical-align: middle; margin-right: 10px; overflow: hidden; }
  .bar i { display: block; height: 100%; background: var(--ink-2); border-radius: 3px; }
  .cmd {
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    padding: 12px 14px; background: var(--bg-subtle); border: 1px solid var(--line); border-radius: var(--radius);
    font-family: var(--mono); font-size: 12.5px; color: var(--ink);
  }
  .cmd code { white-space: pre-wrap; word-break: break-all; font-family: inherit; }

  /* ---------- Selection dock ---------- */
  .dock {
    position: fixed; left: 0; right: 0; bottom: 20px; z-index: 50;
    width: min(860px, calc(100vw - 32px)); margin: 0 auto;
    display: none; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px 16px;
    padding: 10px 12px 10px 18px; border-radius: 10px;
    background: #18181B; color: #E4E4E7;
    box-shadow: 0 12px 32px rgba(0, 0, 0, .22), 0 2px 6px rgba(0, 0, 0, .12);
  }
  .dock.visible { display: flex; }
  .dock-info { font-size: 13px; min-width: 0; }
  .dock-info strong { color: #FFFFFF; font-family: var(--mono); }
  .dock-actions { display: flex; flex-wrap: wrap; gap: 6px; }
  .dock-btn {
    border: 1px solid #3F3F46; background: #27272A; color: #F4F4F5; cursor: pointer;
    padding: 6px 12px; border-radius: 6px; font-size: 12.5px; font-weight: 500;
  }
  .dock-btn:hover { background: #3F3F46; }
  .dock-btn.primary { background: #FFFFFF; border-color: #FFFFFF; color: #18181B; }
  .dock-btn.primary:hover { background: #E4E4E7; }

  @media (max-width: 880px) {
    .layer { grid-template-columns: 10px minmax(0, 1fr) auto; }
    .layer .layer-detail, .layer .layer-arrow { grid-column: 2 / -1; }
    .wrap { padding: 0 20px; }
    .pick { grid-template-columns: 1fr; gap: 14px; }
    .pick-list.as-grid { grid-template-columns: 1fr; }
    .doc-title { font-size: 22px; }
  }
</style>
</head>
<body>

<header class="doc-head">
  <div class="wrap">
    <div class="eyebrow" id="eyebrow"></div>
    <h1 class="doc-title" id="doc-title"></h1>
    <div class="stats" id="stats"></div>
  </div>
</header>

<nav class="tabbar" aria-label="视图切换">
  <div class="wrap"><ul class="nav-tabs" id="nav-tabs"></ul></div>
</nav>

<main class="wrap" id="view-root"></main>

<div class="dock" id="selection-dock" role="region" aria-label="检出清单">
  <div class="dock-info" id="dock-info"></div>
  <div class="dock-actions">
    <button class="dock-btn primary" id="btn-copy-checkout">复制稀疏检出命令</button>
    <button class="dock-btn" id="btn-copy-pursue">复制定向追击命令</button>
    <button class="dock-btn" id="btn-clear-sel">清空</button>
  </div>
</div>

<script id="gh-ref-data" type="application/json">__PAYLOAD_JSON__</script>
<script>
(function () {
  "use strict";
  const DATA = JSON.parse(document.getElementById("gh-ref-data").textContent);

  const ROLE_TEXT = {
    direct_peer: "直接对标",
    submodule_ref: "局部模块",
    cross_domain_ref: "跨界同构",
    library_block: "底层积木",
    qualified_backup: "长尾备查"
  };
  const LANG_COLORS = {
    "Python": "#3572A5", "C++": "#F34B7D", "C": "#555555", "Jupyter Notebook": "#DA5B0B",
    "TypeScript": "#3178C6", "JavaScript": "#E3B341", "Rust": "#DEA584", "Go": "#00ADD8",
    "Fortran": "#4D41B1", "Julia": "#A270BA", "MATLAB": "#E16737", "Shell": "#89E051",
    "Java": "#B07219", "TeX": "#3D6117", "HTML": "#E34C26", "Cuda": "#3A4E3A", "CUDA": "#3A4E3A",
    "C#": "#178600", "Kotlin": "#A97BFF", "Swift": "#F05138", "Vue": "#41B883", "Dart": "#00B4AB"
  };
  const LAYER_COLORS = ["#4F6D9A", "#5E9C8F", "#C49A45", "#B86F6F", "#7D6BB0", "#6E8B5A", "#9A9AA3"];

  const lenses0 = (DATA.pick_lenses && DATA.pick_lenses.length) ? DATA.pick_lenses : null;
  const state = {
    tab: "picks",
    pickLens: lenses0 ? lenses0[0].id : "goal",
    pickLayout: "list",
    strategyExpanded: false,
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

  /* ---------- helpers ---------- */
  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }
  function safeUrl(u) { const s = String(u || ""); return /^https?:\/\//i.test(s) ? s : "#"; }
  function fmtNum(n) { const v = Number(n || 0); return v >= 1000 ? v.toLocaleString("en-US") : String(v); }
  function pad2(n) { return n < 10 ? "0" + n : String(n); }
  function splitRepo(full) {
    const s = String(full || ""); const i = s.indexOf("/");
    return i < 0 ? { owner: "", name: s } : { owner: s.slice(0, i + 1), name: s.slice(i + 1) };
  }
  function shortName(full) { const p = String(full || "").split("/"); return p[p.length - 1]; }
  function cleanTitle(raw, sid) {
    let t = String(raw || "GitHub 开源选型简报").trim();
    if (sid) {
      const e = sid.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      t = t.replace(new RegExp("\\s*[\\(（]" + e + "[\\)）]\\s*$"), "").trim();
    }
    return t;
  }
  function licenseText(lic) {
    const s = String(lic || "");
    if (!s || s.toUpperCase() === "NOASSERTION" || s.toUpperCase() === "NONE" || s === "无协议") return "";
    return s;
  }
  function langHtml(lang) {
    if (!lang) return "";
    const c = LANG_COLORS[lang] || "#A1A1AA";
    return '<span class="lang"><i style="background:' + c + '"></i>' + esc(lang) + '</span>';
  }
  function repoLink(r, cls) {
    const p = splitRepo(r.repo);
    return '<a class="' + cls + '" href="' + safeUrl(r.url) + '" target="_blank" rel="noopener">' +
      '<span class="owner">' + esc(p.owner) + '</span><span class="name">' + esc(p.name) + '</span></a>';
  }
  function riskTags(tags) {
    return (tags || []).map(t => '<span class="tag risk">' + esc(t) + '</span>').join("");
  }

  /* ---------- header & tabs ---------- */
  function renderHeader() {
    const m = DATA.meta;
    document.getElementById("eyebrow").innerHTML =
      '<span class="brand">GitScope</span><span class="sep">/</span>' +
      '<span>开源参考选型简报</span><span class="sep">·</span>' +
      '<span class="mono">' + esc(m.session_id) + '</span><span class="sep">·</span>' +
      '<span>' + esc(m.generated_date) + '</span>';
    document.getElementById("doc-title").textContent = cleanTitle(m.title, m.session_id);
    const conv = m.converged ? "已收敛" : "未收敛";
    const items = [
      [fmtNum(m.total_touched), "", "多通道触达仓库"],
      [fmtNum(m.total_reviewed), "", "逐仓审阅"],
      [fmtNum(m.total_valuable), "核心 " + m.total_core + " / 备查 " + m.total_backup, "合格保留"],
      [String(m.rounds), "轮 · 末轮增量 " + m.marginal_gain_pct + "%", "检索轮次（" + conv + "）"]
    ];
    document.getElementById("stats").innerHTML = items.map(it =>
      '<div class="stat"><span class="stat-v">' + esc(it[0]) + (it[1] ? '<small>' + esc(it[1]) + '</small>' : '') +
      '</span><span class="stat-k">' + esc(it[2]) + '</span></div>'
    ).join("");
  }

  function renderTabs() {
    const lensN = lenses0 && lenses0.length > 1 ? (DATA.unique_curated_count || DATA.picks.length) : DATA.picks.length;
    const tabs = [
      { id: "picks", label: "精选推荐", count: lensN },
      { id: "subtasks", label: "子任务矩阵", count: DATA.subtasks.length || DATA.meta.total_core },
      { id: "all", label: "全部候选台账", count: DATA.repos.length },
      { id: "audit", label: "召回与覆盖审计", count: DATA.channels.length }
    ];
    const ul = document.getElementById("nav-tabs");
    ul.innerHTML = tabs.map(t =>
      '<li><button class="nav-tab' + (state.tab === t.id ? " active" : "") + '" data-tab="' + t.id + '">' +
      esc(t.label) + '<span class="tab-count">' + esc(t.count) + '</span></button></li>'
    ).join("");
    ul.querySelectorAll(".nav-tab").forEach(b => b.addEventListener("click", () => switchTab(b.dataset.tab)));
  }

  function switchTab(tab, keepScroll) {
    if (!["picks", "subtasks", "all", "audit"].includes(tab)) tab = "picks";
    state.tab = tab;
    if (location.hash !== "#/" + tab) history.replaceState(null, "", "#/" + tab);
    renderTabs();
    renderView();
    if (!keepScroll) {
      const bar = document.querySelector(".tabbar");
      const top = bar ? bar.offsetTop : 0;
      if (window.scrollY > top) window.scrollTo({ top: top, behavior: "instant" });
    }
  }

  /* ---------- Page 1: picks ---------- */
  function renderPicksView() {
    const lenses = lenses0 || [{ id: "goal", label: "目标综合", algorithm_tag: "", rationale: "", picks: DATA.picks || [] }];
    const active = lenses.find(l => l.id === state.pickLens) || lenses[0];
    state.pickLens = active.id;
    const picks = active.picks || [];
    const uniq = DATA.unique_curated_count || picks.length;
    const multi = lenses.length > 1;

    // strategy note
    const note = String(DATA.strategy_note || "").trim();
    const long = note.length > 160;
    const noteHtml = note
      ? '<section class="block">' +
          '<span class="lede-label">选型思路</span>' +
          '<p class="lede' + (long && !state.strategyExpanded ? " clamped" : "") + '">' + esc(note) + '</p>' +
          (long ? '<div style="margin-top:6px"><button class="text-btn" id="btn-note">' + (state.strategyExpanded ? "收起" : "展开全文") + '</button></div>' : '') +
        '</section>'
      : '';

    // landscape
    let landHtml = "";
    const layers = DATA.landscape_layers || [];
    if (layers.length) {
      const sum = layers.reduce((a, l) => a + Number(l.repo_count || 0), 0) || 1;
      const segs = layers.map((ly, i) =>
        '<span class="dist-seg landscape-jump" data-lidx="' + i + '" title="' + esc(ly.layer_name + " · " + ly.repo_count + " 仓") +
        '" style="flex:' + Math.max(1, Number(ly.repo_count || 0)) + ';background:' + LAYER_COLORS[i % LAYER_COLORS.length] + '"></span>'
      ).join("");
      const total = Math.max(1, DATA.repos.length);
      const rows = layers.map((ly, i) => {
        const reps = (ly.representatives || []).slice(0, 3);
        const pct = Math.round(Number(ly.repo_count || 0) / total * 100);
        return '<button type="button" class="layer landscape-jump" data-lidx="' + i + '">' +
            '<span class="swatch" style="background:' + LAYER_COLORS[i % LAYER_COLORS.length] + '"></span>' +
            '<span class="layer-name">' + esc(ly.layer_name) + '</span>' +
            '<span class="layer-count">' + esc(ly.repo_count) + '<span>仓 · ' + pct + '%</span></span>' +
            '<span class="layer-detail" style="min-width:0">' +
              (ly.summary ? '<p class="layer-sum" style="margin:0" title="' + esc(ly.summary) + '">' + esc(ly.summary) + '</p>' : '') +
              (reps.length ? '<span class="layer-reps" style="display:block" title="' + esc(reps.join(" · ")) + '">代表：' +
                reps.map(r => '<b>' + esc(shortName(r)) + '</b>').join('<span class="sep"> · </span>') + '</span>' : '') +
            '</span>' +
            '<span class="layer-arrow" aria-hidden="true">→</span>' +
          '</button>';
      }).join("");
      landHtml =
        '<section class="block">' +
          '<div class="block-head"><div class="block-head-l"><h2 class="block-title">全局分层汇总</h2>' +
          '<span class="block-meta">' + DATA.repos.length + ' 个合格仓库 · ' + layers.length + ' 个层级 · 占比按全库计，层间可重叠 · 点击查看明细</span></div></div>' +
          '<div class="dist-bar">' + segs + '</div>' +
          '<div class="layer-grid">' + rows + '</div>' +
        '</section>';
    }

    // lens bar
    const lensBar = multi
      ? '<div class="lens-tabs" role="tablist" aria-label="推荐视角">' + lenses.map(l =>
          '<button class="lens-btn' + (l.id === active.id ? " active" : "") + '" role="tab" aria-selected="' + (l.id === active.id) + '" data-lens="' + esc(l.id) + '">' +
          esc(l.label) + '<span class="lens-cnt">' + (l.picks ? l.picks.length : 0) + '</span></button>'
        ).join("") + '</div>'
      : '';
    const lensMeta = (active.algorithm_tag || active.rationale)
      ? '<div class="lens-meta-bar">' +
          (active.algorithm_tag ? '<span class="lens-algo">' + esc(active.algorithm_tag) + '</span>' : '') +
          (active.rationale ? '<span>' + esc(active.rationale) + '</span>' : '') +
        '</div>'
      : '';
    const layoutSeg =
      '<div class="seg" aria-label="排版">' +
        '<button data-layout="list" class="' + (state.pickLayout === "list" ? "active" : "") + '">列表</button>' +
        '<button data-layout="grid" class="' + (state.pickLayout === "grid" ? "active" : "") + '">卡片</button>' +
      '</div>';

    const items = picks.map(p => {
      const sel = state.selected.has(p.repo);
      const lic = licenseText(p.license);
      const facts = [
        '<span class="mono">★ ' + fmtNum(p.stars) + '</span>',
        langHtml(p.lang),
        lic ? '<span>' + esc(lic) + '</span>' : '',
        p.pushed ? '<span>更新于 ' + esc(p.pushed) + '</span>' : ''
      ].filter(Boolean).join("");
      let consensus = "";
      if (multi && p.matched_lenses && p.matched_lenses.length >= 2) {
        consensus = '<span class="tag ok" title="' + esc("同时出现在：" + p.matched_lenses.join("、")) + '">' + p.matched_lenses.length + ' 个视角共同推荐</span>';
      } else if (multi && active.id !== "goal") {
        consensus = '<span class="tag uniq">仅此视角推荐</span>';
      }
      const tags = (p.category ? '<span class="tag">' + esc(p.category) + '</span>' : '') + consensus + riskTags(p.risk_tags);
      const paths = (p.takeaway_paths || []).slice(0, 5);
      const slot = p.slot_label && p.slot_label !== "推荐参考" ? p.slot_label : "";
      return '<article class="pick' + (sel ? " is-selected" : "") + '">' +
          '<div class="pick-side">' +
            '<span class="pick-idx">' + pad2(p.index) + '</span>' +
            '<div style="min-width:0">' +
              repoLink(p, "pick-repo") +
              '<div class="facts">' + facts + '</div>' +
              (tags ? '<div class="tags">' + tags + '</div>' : '') +
              '<div class="select-row"><label class="chk"><input type="checkbox" class="repo-check" data-repo="' + esc(p.repo) + '"' + (sel ? " checked" : "") + ' />加入检出清单</label></div>' +
            '</div>' +
          '</div>' +
          '<div class="pick-body">' +
            ((slot || p.rank_signal) ? '<div class="pick-slot">' +
              (slot ? '<span class="slot-label">' + esc(slot) + '</span>' : '') +
              (p.rank_signal ? '<span class="rank-sig">' + esc(p.rank_signal) + '</span>' : '') +
            '</div>' : '') +
            '<p class="pick-fit">' + esc(p.fit_reason) + '</p>' +
            '<dl class="pick-dl">' +
              '<dt>重点看</dt><dd>' + (paths.length
                ? '<span class="paths">' + paths.map(x => '<span class="path">' + esc(x) + '</span>').join("") + '</span>'
                : '仓库根目录与 README') + '</dd>' +
              '<dt>注意</dt><dd>' + esc(p.caveat || "暂无明显限制，按需借鉴。") + '</dd>' +
            '</dl>' +
          '</div>' +
        '</article>';
    }).join("");

    const rest = Math.max(0, DATA.repos.length - uniq);
    const foot =
      '<div class="picks-foot">' +
        '<span>其余 ' + rest + ' 个合格仓库未进入精选，均完整保留在子页面中。</span>' +
        '<span class="actions">' +
          '<button class="btn" id="go-subtasks">按子任务浏览（' + DATA.meta.total_core + '）</button>' +
          '<button class="btn" id="go-all">查看全部候选（' + DATA.repos.length + '）</button>' +
        '</span>' +
      '</div>';

    const root = document.getElementById("view-root");
    root.innerHTML = noteHtml + landHtml +
      '<section class="block">' +
        '<div class="block-head">' +
          '<div class="block-head-l"><h2 class="block-title">' + (multi ? "多维度精选推荐" : "精选推荐") + '</h2>' +
          '<span class="block-meta">' + (multi ? lenses.length + " 个视角 · 合计 " + uniq + " 个不重复仓库" : picks.length + " 个仓库") + '</span></div>' +
          layoutSeg +
        '</div>' +
        lensBar + lensMeta +
        '<div class="pick-list' + (state.pickLayout === "grid" ? " as-grid" : "") + '">' + items + '</div>' +
        foot +
      '</section>';

    bindChecks(root, true);
    const bn = document.getElementById("btn-note");
    if (bn) bn.addEventListener("click", () => { state.strategyExpanded = !state.strategyExpanded; renderPicksView(); });
    root.querySelectorAll(".lens-btn").forEach(b => b.addEventListener("click", () => { state.pickLens = b.dataset.lens; renderPicksView(); }));
    root.querySelectorAll(".seg button").forEach(b => b.addEventListener("click", () => { state.pickLayout = b.dataset.layout; renderPicksView(); }));
    root.querySelectorAll(".landscape-jump").forEach(b => b.addEventListener("click", () => {
      const ly = layers[Number(b.dataset.lidx)];
      if (!ly) return;
      if (ly.filter_category) {
        state.category = ly.filter_category; state.q = ""; state.tier = "all"; state.ledgerLimit = 100;
        switchTab("all");
      } else if (ly.filter_subtask) {
        state.subtaskFilter = ly.filter_subtask; switchTab("subtasks");
      } else {
        switchTab("all");
      }
    }));
    document.getElementById("go-subtasks").addEventListener("click", () => switchTab("subtasks"));
    document.getElementById("go-all").addEventListener("click", () => switchTab("all"));
  }

  /* ---------- shared table ---------- */
  const TABLE_HEAD = '<thead><tr><th></th><th>仓库</th><th>角色 / 子任务</th><th>星标 / 语言 / 协议</th><th>参考说明</th></tr></thead>';

  function tableRows(list) {
    return list.map(r => {
      const checked = state.selected.has(r.repo) ? " checked" : "";
      const st = r.subtasks && r.subtasks.length ? r.subtasks.join(", ") : "";
      const lic = licenseText(r.license) || "无协议";
      const paths = r.paths && r.paths.length ? "路径 " + r.paths.slice(0, 3).join(", ") : "";
      const chs = r.channels && r.channels.length ? "来源 " + r.channels.slice(0, 3).join(", ") : "";
      const tags = (r.category ? '<span class="tag">' + esc(r.category) + '</span>' : '') + riskTags(r.risk_tags);
      return '<tr>' +
        '<td class="td-check"><input type="checkbox" class="repo-check" data-repo="' + esc(r.repo) + '"' + checked + ' aria-label="选择 ' + esc(r.repo) + '" /></td>' +
        '<td class="td-repo">' + repoLink(r, "") + (tags ? '<div class="td-tags">' + tags + '</div>' : '') + '</td>' +
        '<td class="td-role">' + esc(ROLE_TEXT[r.verdict] || r.verdict) + (st ? '<span class="sub mono">' + esc(st) + '</span>' : '') + '</td>' +
        '<td class="td-meta"><span class="mono">★ ' + fmtNum(r.stars) + '</span>' +
          '<span class="sub">' + (r.lang ? langHtml(r.lang) : "—") + '</span>' +
          '<span class="sub">' + esc(lic + (r.pushed ? " · " + r.pushed : "")) + '</span></td>' +
        '<td class="td-note">' + esc(r.note || r.desc) +
          ((paths || chs) ? '<span class="sub mono">' + esc([paths, chs].filter(Boolean).join(" · ")) + '</span>' : '') + '</td>' +
      '</tr>';
    }).join("");
  }

  /* ---------- Subtasks ---------- */
  function renderSubtasksView() {
    const core = DATA.repos.filter(r => r.is_core);
    const sts = DATA.subtasks || [];
    const unmapped = core.filter(r => !r.subtasks || !r.subtasks.length);
    const chips = [{ id: "ALL", label: "全部", n: core.length }]
      .concat(sts.map(s => ({ id: s.id, label: s.id + " " + s.name, n: core.filter(r => r.subtasks.includes(s.id)).length })));
    if (unmapped.length) chips.push({ id: "UNMAPPED", label: "未挂子任务", n: unmapped.length });

    const chipHtml = '<div class="chip-row">' + chips.map(c =>
      '<button class="chip' + (state.subtaskFilter === c.id ? " active" : "") + '" data-st="' + esc(c.id) + '">' +
      esc(c.label) + '<span class="n">' + c.n + '</span></button>'
    ).join("") + '</div>';

    const targets = state.subtaskFilter === "ALL" ? sts : sts.filter(s => s.id === state.subtaskFilter);
    const blocks = targets.map(s => {
      const list = core.filter(r => r.subtasks.includes(s.id));
      return '<section class="st-section">' +
        '<div class="st-head"><span class="st-id">' + esc(s.id) + '</span><h2 class="st-title">' + esc(s.name) + '</h2><span class="tab-count">' + list.length + ' 仓</span></div>' +
        (s.description ? '<p class="st-desc">' + esc(s.description) + '</p>' : '') +
        (list.length
          ? '<div class="table-wrap"><table class="data-table">' + TABLE_HEAD + '<tbody>' + tableRows(list) + '</tbody></table></div>'
          : '<div class="empty">该子任务暂无核心仓库。</div>') +
      '</section>';
    });
    if ((state.subtaskFilter === "ALL" || state.subtaskFilter === "UNMAPPED") && unmapped.length) {
      blocks.push('<section class="st-section">' +
        '<div class="st-head"><h2 class="st-title">通用 / 未映射子任务</h2><span class="tab-count">' + unmapped.length + ' 仓</span></div>' +
        '<div class="table-wrap"><table class="data-table">' + TABLE_HEAD + '<tbody>' + tableRows(unmapped) + '</tbody></table></div>' +
      '</section>');
    }

    const root = document.getElementById("view-root");
    root.innerHTML = chipHtml + blocks.join("");
    root.querySelectorAll(".chip").forEach(b => b.addEventListener("click", () => { state.subtaskFilter = b.dataset.st; renderSubtasksView(); }));
    bindChecks(root, false);
  }

  /* ---------- Full ledger ---------- */
  function filtered() {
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
        const hay = (r.repo + " " + (r.category || "") + " " + r.note + " " + r.desc + " " +
          (r.topics || []).join(" ") + " " + (r.channels || []).join(" ") + " " + (r.paths || []).join(" ")).toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
    if (state.sort === "stars") list = list.slice().sort((a, b) => b.stars - a.stars);
    else if (state.sort === "recent") list = list.slice().sort((a, b) => String(b.pushed).localeCompare(String(a.pushed)));
    else if (state.sort === "gem") list = list.slice().sort((a, b) => a.stars - b.stars || b.rrf - a.rrf);
    return list;
  }

  function opt(v, label, cur) { return '<option value="' + esc(v) + '"' + (cur === v ? " selected" : "") + '>' + esc(label) + '</option>'; }

  function renderLedgerView() {
    const cats = DATA.categories || [];
    const catSel = cats.length
      ? '<select id="ledger-cat" class="select-ctrl" aria-label="LLM 分类">' + opt("all", "全部 LLM 分类", state.category) +
        cats.map(c => opt(c.name, c.name + "（" + c.count + "）", state.category)).join("") + '</select>'
      : '';
    const root = document.getElementById("view-root");
    root.innerHTML =
      '<div class="toolbar">' +
        '<div class="toolbar-row">' +
          '<div class="search"><svg width="14" height="14" viewBox="0 0 16 16" fill="none" aria-hidden="true"><circle cx="7" cy="7" r="4.8" stroke="currentColor" stroke-width="1.5"/><path d="M10.6 10.6L14 14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>' +
            '<input id="ledger-search" class="search-input" type="search" placeholder="搜索仓库名、分类、描述、路径或来源通道（按 / 聚焦）" value="' + esc(state.q) + '" /></div>' +
          catSel +
          '<select id="ledger-tier" class="select-ctrl" aria-label="等级">' +
            opt("all", "全部等级（" + DATA.repos.length + "）", state.tier) +
            opt("core", "核心（" + DATA.meta.total_core + "）", state.tier) +
            opt("backup", "长尾备查（" + DATA.meta.total_backup + "）", state.tier) + '</select>' +
          '<select id="ledger-role" class="select-ctrl" aria-label="角色">' + opt("all", "全部角色", state.role) +
            Object.keys(ROLE_TEXT).map(k => opt(k, ROLE_TEXT[k], state.role)).join("") + '</select>' +
          '<select id="ledger-sort" class="select-ctrl" aria-label="排序">' +
            opt("default", "综合排序", state.sort) + opt("stars", "星标从高到低", state.sort) +
            opt("recent", "最近更新", state.sort) + opt("gem", "冷门优先", state.sort) + '</select>' +
        '</div>' +
        '<div class="toggles">' +
          '<label class="chk"><input type="checkbox" id="f-lowstar"' + (state.onlyLowStar ? " checked" : "") + ' />仅冷门（&lt;50★）</label>' +
          '<label class="chk"><input type="checkbox" id="f-zero"' + (state.onlyZeroReadme ? " checked" : "") + ' />仅极简 / 无 README</label>' +
          '<label class="chk"><input type="checkbox" id="f-snow"' + (state.onlySnowball ? " checked" : "") + ' />仅二跳滚雪球发现</label>' +
          '<label class="chk"><input type="checkbox" id="f-lic"' + (state.hideNoLicense ? " checked" : "") + ' />隐藏无协议仓库</label>' +
          '<span class="match-counter" id="ledger-match-count"></span>' +
        '</div>' +
      '</div>' +
      '<div id="ledger-host"></div>';

    const update = () => {
      const list = filtered();
      document.getElementById("ledger-match-count").textContent = list.length + " / " + DATA.repos.length + " 仓";
      const host = document.getElementById("ledger-host");
      if (!list.length) { host.innerHTML = '<div class="empty">没有符合当前筛选条件的仓库。</div>'; return; }
      const slice = list.slice(0, state.ledgerLimit);
      host.innerHTML = '<div class="table-wrap"><table class="data-table">' + TABLE_HEAD + '<tbody>' + tableRows(slice) + '</tbody></table>' +
        (list.length > slice.length
          ? '<div class="load-more"><button class="btn" id="btn-more">再加载 100 条（剩余 ' + (list.length - slice.length) + '）</button>' +
            '<button class="btn" id="btn-all-rows">全部展开（' + list.length + '）</button></div>'
          : '') + '</div>';
      bindChecks(host, false);
      const m = document.getElementById("btn-more");
      if (m) m.addEventListener("click", () => { state.ledgerLimit += 100; update(); });
      const a = document.getElementById("btn-all-rows");
      if (a) a.addEventListener("click", () => { state.ledgerLimit = list.length; update(); });
    };
    const on = (id, ev, fn) => { const el = document.getElementById(id); if (el) el.addEventListener(ev, e => { fn(e.target); update(); }); };
    on("ledger-search", "input", t => { state.q = t.value; state.ledgerLimit = 100; });
    on("ledger-cat", "change", t => { state.category = t.value; state.ledgerLimit = 100; });
    on("ledger-tier", "change", t => { state.tier = t.value; state.ledgerLimit = 100; });
    on("ledger-role", "change", t => { state.role = t.value; state.ledgerLimit = 100; });
    on("ledger-sort", "change", t => { state.sort = t.value; });
    on("f-lowstar", "change", t => { state.onlyLowStar = t.checked; state.ledgerLimit = 100; });
    on("f-zero", "change", t => { state.onlyZeroReadme = t.checked; state.ledgerLimit = 100; });
    on("f-snow", "change", t => { state.onlySnowball = t.checked; state.ledgerLimit = 100; });
    on("f-lic", "change", t => { state.hideNoLicense = t.checked; state.ledgerLimit = 100; });
    update();
  }

  /* ---------- Audit ---------- */
  function renderAuditView() {
    const m = DATA.meta;
    const maxT = Math.max(1, ...DATA.channels.map(c => c.touched));
    const rows = DATA.channels.map(c => {
      const pct = Math.round(c.touched / maxT * 100);
      const rate = c.touched ? Math.round(c.valuable / c.touched * 100) : 0;
      return '<tr><td class="td-repo" style="font-family:var(--mono);font-size:12.5px">' + esc(c.channel) + '</td>' +
        '<td class="td-meta"><span class="bar"><i style="width:' + pct + '%"></i></span><span class="mono">' + c.touched + '</span></td>' +
        '<td class="td-meta"><span class="mono">' + c.valuable + '</span></td>' +
        '<td class="td-meta"><span class="mono">' + rate + '%</span></td></tr>';
    }).join("");
    const junk = Object.entries(m.junk_breakdown || {});
    const junkStr = junk.length ? junk.map(([k, v]) => k + " " + v).join("，") : "无";
    const cmd = "gitscope pursue --session " + m.session_id + " --subtask S1 --seeds " +
      (DATA.picks.slice(0, 2).map(p => p.repo).join(",") || "owner/repo");

    document.getElementById("view-root").innerHTML =
      '<div class="kpi-grid">' +
        [[m.total_touched, "独立触达仓库"], [m.total_reviewed, "逐仓审阅（非垃圾仓 100%）"], [m.total_valuable, "无损保留合格仓"], [m.total_junk, "硬红线剔除（空壳 / 失效）"]]
          .map(k => '<div class="kpi"><div class="kpi-v">' + fmtNum(k[0]) + '</div><div class="kpi-k">' + esc(k[1]) + '</div></div>').join("") +
      '</div>' +
      '<section class="block"><div class="block-head"><h2 class="block-title">收敛判定</h2></div>' +
        '<p class="prose">' + esc(m.convergence_reason || "—") + '。硬红线剔除明细：' + esc(junkStr) + '。</p></section>' +
      '<section class="block"><div class="block-head"><h2 class="block-title">召回通道贡献</h2><span class="block-meta">' + DATA.channels.length + ' 个通道</span></div>' +
        '<div class="table-wrap"><table class="data-table"><thead><tr><th>通道</th><th>触达仓库</th><th>入选合格</th><th>有效率</th></tr></thead><tbody>' + rows + '</tbody></table></div></section>' +
      '<section class="block"><div class="block-head"><h2 class="block-title">增量定向深挖</h2></div>' +
        '<div class="cmd"><code>' + esc(cmd) + '</code><button class="btn" id="btn-copy-audit">复制</button></div></section>';
    document.getElementById("btn-copy-audit").addEventListener("click", function () { copyText(this, cmd); });
  }

  function renderView() {
    if (state.tab === "picks") renderPicksView();
    else if (state.tab === "subtasks") renderSubtasksView();
    else if (state.tab === "all") renderLedgerView();
    else renderAuditView();
  }

  /* ---------- selection ---------- */
  function bindChecks(container, rerenderPicks) {
    container.querySelectorAll(".repo-check").forEach(cb => cb.addEventListener("change", () => {
      if (cb.checked) state.selected.add(cb.dataset.repo); else state.selected.delete(cb.dataset.repo);
      updateDock();
      if (rerenderPicks) {
        const art = cb.closest(".pick");
        if (art) art.classList.toggle("is-selected", cb.checked);
      }
    }));
  }

  function updateDock() {
    const dock = document.getElementById("selection-dock");
    const n = state.selected.size;
    dock.classList.toggle("visible", n > 0);
    if (!n) return;
    const list = Array.from(state.selected);
    const preview = list.slice(0, 2).map(shortName).join("、") + (list.length > 2 ? " 等" : "");
    document.getElementById("dock-info").innerHTML = '已选 <strong>' + n + '</strong> 个仓库：' + esc(preview);
  }

  function copyText(btn, text) {
    const orig = btn.textContent;
    const done = () => { btn.textContent = "已复制"; setTimeout(() => { btn.textContent = orig; }, 1400); };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(() => window.prompt("复制以下命令：", text));
    } else {
      window.prompt("复制以下命令：", text);
    }
  }

  document.getElementById("btn-copy-checkout").addEventListener("click", function () {
    const map = new Map(DATA.repos.map(r => [r.repo, r]));
    const cmds = Array.from(state.selected).map(name => {
      const r = map.get(name);
      const paths = r && r.paths && r.paths.length ? r.paths.slice(0, 3).join(",") : "SKILL.md,README.md";
      return "gitscope checkout sparse --repo " + name + ' --paths "' + paths + '"';
    });
    copyText(this, cmds.join("\n"));
  });
  document.getElementById("btn-copy-pursue").addEventListener("click", function () {
    copyText(this, "gitscope pursue --session " + DATA.meta.session_id + " --subtask S1 --seeds " + Array.from(state.selected).join(","));
  });
  document.getElementById("btn-clear-sel").addEventListener("click", function () {
    state.selected.clear(); updateDock(); renderView();
  });

  window.addEventListener("hashchange", () => {
    const h = location.hash.replace(/^#\/?/, "");
    if (h && h !== state.tab) switchTab(h);
  });
  window.addEventListener("keydown", e => {
    if (e.key === "/" && state.tab === "all" && !/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) {
      e.preventDefault();
      const el = document.getElementById("ledger-search");
      if (el) el.focus();
    }
  });

  renderHeader();
  const h0 = location.hash.replace(/^#\/?/, "");
  switchTab(["picks", "subtasks", "all", "audit"].includes(h0) ? h0 : "picks", true);
})();
</script>
</body>
</html>
"""
