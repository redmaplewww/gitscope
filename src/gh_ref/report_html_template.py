"""Studio-grade offline self-contained HTML/CSS/JS template for GitScope reports.

Design system:
- Light studio palette: calm gallery canvas (#F6F7F9), crisp elevated white cards (#FFFFFF),
  authoritative slate-900 ink (#0F172A), single deep studio navy accent (#1E3A5F),
  restrained semantic tints (teal consensus, indigo unique-discovery, warm amber caveats).
- Consistent 1240px shell across all 4 hash-routed views (zero sideways jump on tab switch).
- Page 1 engineered so Hero + 1-row Bento Landscape + Multi-Lens Switcher + top Pick Cards
  appear cleanly above the fold on desktop (1280px+).
- 100% offline, zero CDN requests, zero emojis, zero flashy AI gradients.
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
    --canvas: #F5F6F8;
    --surface: #FFFFFF;
    --surface-subtle: #F8FAFC;
    --surface-muted: #EEF1F5;
    --border: #E4E7EC;
    --border-strong: #CBD5E1;
    --ink: #0F172A;
    --ink-2: #334155;
    --ink-3: #64748B;
    --accent: #1E3A5F;
    --accent-hover: #152B47;
    --accent-soft: #EEF4FA;
    --accent-border: #C7D9EC;
    --teal-ink: #0F766E;
    --teal-bg: #F0FDFA;
    --teal-border: #99F6E4;
    --indigo-ink: #4338CA;
    --indigo-bg: #EEF2FF;
    --indigo-border: #C7D2FE;
    --warn-ink: #B45309;
    --warn-bg: #FFFBEB;
    --warn-border: #FDE68A;
    --shadow-xs: 0 1px 2px rgba(15, 23, 42, 0.04);
    --shadow-sm: 0 2px 8px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04);
    --shadow-dock: 0 16px 36px rgba(15, 23, 42, 0.24), 0 4px 12px rgba(15, 23, 42, 0.14);
    --radius-sm: 6px;
    --radius-md: 10px;
    --radius-lg: 12px;
    --font-sans: "Inter", -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei UI", "Segoe UI", sans-serif;
    --font-mono: "JetBrains Mono", "Cascadia Code", "SF Mono", "Menlo", "Consolas", monospace;
  }

  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    background: var(--canvas);
    color: var(--ink);
    font-family: var(--font-sans);
    font-size: 14px;
    line-height: 1.6;
    -webkit-font-smoothing: antialiased;
    font-variant-numeric: tabular-nums;
  }

  a { color: var(--accent); text-decoration: none; }
  a:hover { text-decoration: underline; }
  button { font-family: inherit; }

  /* Sticky Top Glass Navbar */
  .topbar {
    position: sticky;
    top: 0;
    z-index: 40;
    background: rgba(255, 255, 255, 0.9);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--border);
  }
  .topbar-inner {
    max-width: 1240px;
    margin: 0 auto;
    padding: 0 24px;
    min-height: 56px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
  }
  .brand {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    flex-shrink: 0;
  }
  .brand-mark {
    width: 24px;
    height: 24px;
    border-radius: 6px;
    background: var(--accent);
    color: #FFFFFF;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    box-shadow: var(--shadow-xs);
  }
  .brand-name {
    font-size: 15px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--ink);
  }
  .session-pill {
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--ink-3);
    background: var(--surface-muted);
    padding: 2px 7px;
    border-radius: 5px;
    border: 1px solid var(--border);
  }

  .nav-tabs {
    display: flex;
    align-items: center;
    gap: 4px;
    list-style: none;
    margin: 0;
    padding: 0;
    flex-wrap: wrap;
  }
  .nav-tab {
    background: transparent;
    border: none;
    border-radius: 7px;
    padding: 7px 12px;
    font-size: 13.5px;
    font-weight: 500;
    color: var(--ink-3);
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    transition: background 0.14s ease, color 0.14s ease;
  }
  .nav-tab:hover { background: var(--surface-muted); color: var(--ink); }
  .nav-tab.active {
    background: var(--accent-soft);
    color: var(--accent);
    font-weight: 600;
  }
  .tab-count {
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 600;
    padding: 1px 6px;
    border-radius: 99px;
    background: rgba(15, 23, 42, 0.06);
    color: var(--ink-3);
  }
  .nav-tab.active .tab-count {
    background: #FFFFFF;
    color: var(--accent);
    box-shadow: 0 1px 1px rgba(15, 23, 42, 0.06);
  }

  .topbar-right {
    display: flex;
    align-items: center;
    gap: 10px;
    font-family: var(--font-mono);
    font-size: 11.5px;
    color: var(--ink-3);
    flex-shrink: 0;
  }
  .conv-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #10B981;
    display: inline-block;
    margin-right: 4px;
  }

  /* Consistent Main Container */
  .shell {
    max-width: 1240px;
    margin: 0 auto;
    padding: 20px 24px 104px;
  }

  /* Page 1 Compact Hero Card */
  .hero-band {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 16px 20px;
    box-shadow: var(--shadow-xs);
    margin-bottom: 16px;
  }
  .hero-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
  }
  .hero-title-wrap {
    flex: 1 1 480px;
    min-width: 0;
  }
  .doc-title {
    margin: 0;
    font-size: 20px;
    font-weight: 700;
    line-height: 1.3;
    letter-spacing: -0.02em;
    color: var(--ink);
  }
  .kpi-strip {
    display: flex;
    align-items: stretch;
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    border-radius: 9px;
    overflow: hidden;
    flex-shrink: 0;
  }
  .kpi-cell {
    padding: 6px 13px;
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .kpi-cell:last-child { border-right: none; }
  .kpi-val {
    font-family: var(--font-mono);
    font-size: 14px;
    font-weight: 700;
    color: var(--ink);
    line-height: 1.25;
  }
  .kpi-val.accent { color: var(--accent); }
  .kpi-lbl {
    font-size: 11px;
    color: var(--ink-3);
    line-height: 1.2;
    margin-top: 1px;
  }

  .strategy-row {
    margin-top: 10px;
    padding-top: 10px;
    border-top: 1px solid #F1F5F9;
    display: flex;
    align-items: flex-start;
    gap: 10px;
    font-size: 13px;
    color: var(--ink-2);
  }
  .strategy-pill {
    flex-shrink: 0;
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 600;
    color: var(--accent);
    background: var(--accent-soft);
    border: 1px solid var(--accent-border);
    padding: 2px 7px;
    border-radius: 5px;
    margin-top: 1px;
  }
  .strategy-body {
    flex: 1 1 0;
    min-width: 0;
    margin: 0;
    line-height: 1.55;
  }
  .strategy-body.clamped {
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
  .strategy-toggle {
    flex-shrink: 0;
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    border-radius: 5px;
    padding: 2px 8px;
    font-size: 11.5px;
    font-weight: 500;
    color: var(--accent);
    cursor: pointer;
    margin-top: 1px;
    white-space: nowrap;
  }
  .strategy-toggle:hover { background: var(--accent-soft); border-color: var(--accent-border); }

  /* Section Headers */
  .sec-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin: 18px 0 10px;
    flex-wrap: wrap;
  }
  .sec-title {
    margin: 0;
    font-size: 13px;
    font-weight: 650;
    color: var(--ink-2);
    letter-spacing: 0.01em;
    display: inline-flex;
    align-items: center;
    gap: 8px;
  }
  .sec-sub {
    font-family: var(--font-mono);
    font-size: 11.5px;
    font-weight: 500;
    color: var(--ink-3);
  }

  /* Page 1 Compact 1-Row Bento Landscape Cards */
  .landscape-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(215px, 1fr));
    gap: 12px;
    margin-bottom: 22px;
  }
  .layer-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 13px 14px 12px;
    box-shadow: var(--shadow-xs);
    display: flex;
    flex-direction: column;
    gap: 7px;
    cursor: pointer;
    text-align: left;
    transition: border-color 0.14s ease, box-shadow 0.14s ease, transform 0.14s ease;
  }
  .layer-card:hover {
    border-color: var(--accent-border);
    box-shadow: var(--shadow-sm);
    transform: translateY(-1px);
  }
  .layer-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 8px;
  }
  .layer-name {
    font-size: 13px;
    font-weight: 650;
    color: var(--ink);
    line-height: 1.35;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
  .layer-count {
    font-family: var(--font-mono);
    font-size: 13px;
    font-weight: 700;
    color: var(--accent);
    white-space: nowrap;
    flex-shrink: 0;
  }
  .layer-count small {
    font-size: 10.5px;
    font-weight: 500;
    color: var(--ink-3);
    margin-left: 1px;
  }
  .layer-bar-track {
    height: 3px;
    width: 100%;
    background: var(--surface-muted);
    border-radius: 99px;
    overflow: hidden;
  }
  .layer-bar-fill {
    height: 100%;
    background: var(--accent);
    border-radius: 99px;
    opacity: 0.82;
  }
  .layer-summary {
    font-size: 12px;
    line-height: 1.5;
    color: var(--ink-3);
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    min-height: 36px;
  }
  .layer-foot {
    margin-top: auto;
    padding-top: 7px;
    border-top: 1px solid #F1F5F9;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .layer-reps-line {
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--ink-3);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    flex: 1 1 0;
    min-width: 0;
  }
  .layer-arrow {
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 600;
    color: var(--accent);
    white-space: nowrap;
    flex-shrink: 0;
  }

  /* Page 1 Multi-Lens Control Bar */
  .picks-ctrl-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 10px;
  }
  .lens-track {
    display: inline-flex;
    flex-wrap: wrap;
    gap: 4px;
    background: var(--surface-muted);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 3px;
  }
  .lens-btn {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 13px;
    font-weight: 500;
    color: var(--ink-2);
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    transition: all 0.14s ease;
  }
  .lens-btn:hover { color: var(--ink); background: rgba(255, 255, 255, 0.55); }
  .lens-btn.active {
    background: var(--surface);
    color: var(--accent);
    font-weight: 650;
    border-color: var(--border);
    box-shadow: var(--shadow-xs);
  }
  .lens-cnt {
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--ink-3);
    background: var(--surface-muted);
    padding: 0 5px;
    border-radius: 99px;
  }
  .lens-btn.active .lens-cnt {
    background: var(--accent-soft);
    color: var(--accent);
  }

  .layout-toggle {
    display: inline-flex;
    background: var(--surface-muted);
    border: 1px solid var(--border);
    border-radius: 7px;
    padding: 2px;
    gap: 2px;
  }
  .layout-btn {
    background: transparent;
    border: none;
    border-radius: 5px;
    padding: 4px 9px;
    font-size: 12px;
    color: var(--ink-3);
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }
  .layout-btn.active {
    background: var(--surface);
    color: var(--ink);
    font-weight: 600;
    box-shadow: var(--shadow-xs);
  }

  .lens-meta-bar {
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: 8px;
    padding: 9px 14px;
    margin-bottom: 16px;
    display: flex;
    align-items: baseline;
    flex-wrap: wrap;
    gap: 6px 12px;
    font-size: 12.5px;
    color: var(--ink-2);
    box-shadow: var(--shadow-xs);
  }
  .lens-algo {
    font-family: var(--font-mono);
    font-size: 11.5px;
    font-weight: 600;
    color: var(--accent);
    white-space: nowrap;
  }

  /* Page 1 Pick Cards Grid */
  .pick-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 16px;
  }
  .pick-grid.single-col {
    grid-template-columns: 1fr;
  }
  .pick-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 18px 20px 15px;
    box-shadow: var(--shadow-xs);
    display: flex;
    flex-direction: column;
    gap: 10px;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
  }
  .pick-card:hover {
    border-color: var(--border-strong);
    box-shadow: var(--shadow-sm);
  }
  .pick-card.is-selected {
    border-color: var(--accent);
    box-shadow: 0 0 0 1px var(--accent), var(--shadow-xs);
  }
  .pick-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    flex-wrap: wrap;
  }
  .pick-badges {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
    min-width: 0;
  }
  .pick-num {
    font-family: var(--font-mono);
    font-size: 11.5px;
    font-weight: 700;
    color: var(--accent);
    background: var(--accent-soft);
    padding: 1px 6px;
    border-radius: 5px;
  }
  .cat-chip {
    display: inline-flex;
    align-items: center;
    font-size: 11.5px;
    font-weight: 500;
    padding: 1px 7px;
    border-radius: 5px;
    background: var(--surface-muted);
    color: var(--ink-2);
    border: 1px solid var(--border);
  }
  .consensus-tag {
    display: inline-flex;
    align-items: center;
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 600;
    padding: 1px 7px;
    border-radius: 5px;
    color: var(--teal-ink);
    background: var(--teal-bg);
    border: 1px solid var(--teal-border);
  }
  .unique-tag {
    display: inline-flex;
    align-items: center;
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 600;
    padding: 1px 7px;
    border-radius: 5px;
    color: var(--indigo-ink);
    background: var(--indigo-bg);
    border: 1px solid var(--indigo-border);
  }
  .risk-tag {
    display: inline-flex;
    align-items: center;
    font-family: var(--font-mono);
    font-size: 10.5px;
    font-weight: 600;
    padding: 1px 6px;
    border-radius: 4px;
    color: var(--warn-ink);
    background: var(--warn-bg);
    border: 1px solid var(--warn-border);
  }

  .pick-check-btn {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-family: var(--font-mono);
    font-size: 11.5px;
    font-weight: 500;
    color: var(--ink-3);
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    padding: 3px 9px;
    border-radius: 6px;
    cursor: pointer;
    user-select: none;
    transition: all 0.12s ease;
  }
  .pick-check-btn:hover { border-color: var(--border-strong); color: var(--ink); }
  .pick-check-btn.checked {
    background: var(--accent);
    border-color: var(--accent);
    color: #FFFFFF;
  }
  .pick-check-btn input {
    position: absolute;
    opacity: 0;
    width: 1px;
    height: 1px;
    pointer-events: none;
  }

  .pick-repo-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .pick-repo-link {
    font-family: var(--font-mono);
    font-size: 15.5px;
    line-height: 1.3;
    color: var(--ink);
    display: inline-flex;
    align-items: baseline;
    gap: 2px;
    min-width: 0;
    word-break: break-all;
  }
  .pick-repo-link:hover { text-decoration: none; }
  .pick-repo-link:hover .repo-name { color: var(--accent); text-decoration: underline; text-underline-offset: 3px; }
  .repo-owner { color: var(--ink-3); font-weight: 400; font-size: 13.5px; }
  .repo-name { color: var(--ink); font-weight: 700; }
  .ext-icon {
    color: var(--ink-3);
    margin-left: 4px;
    flex-shrink: 0;
    align-self: center;
  }
  .star-pill {
    font-family: var(--font-mono);
    font-size: 12px;
    font-weight: 650;
    color: var(--ink);
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    padding: 2px 8px;
    border-radius: 6px;
    white-space: nowrap;
    flex-shrink: 0;
  }
  .star-glyph { color: #D97706; margin-right: 3px; }

  .pick-meta-line {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 5px 10px;
    font-family: var(--font-mono);
    font-size: 11.5px;
    color: var(--ink-3);
  }
  .lang-item {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    color: var(--ink-2);
  }
  .lang-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    display: inline-block;
    flex-shrink: 0;
  }
  .meta-sep { color: #CBD5E1; }
  .slot-inline {
    font-family: var(--font-sans);
    font-size: 12px;
    font-weight: 600;
    color: var(--ink-2);
  }

  .pick-fit {
    margin: 0;
    font-size: 13.5px;
    line-height: 1.62;
    color: var(--ink-2);
  }

  .pick-paths-row {
    display: flex;
    align-items: flex-start;
    gap: 8px;
  }
  .paths-lbl {
    font-size: 11.5px;
    color: var(--ink-3);
    white-space: nowrap;
    padding-top: 2px;
  }
  .path-list {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
  }
  .path-chip {
    font-family: var(--font-mono);
    font-size: 11.5px;
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    padding: 1px 7px;
    border-radius: 5px;
    color: var(--ink-2);
  }

  .pick-caveat {
    margin-top: auto;
    padding-top: 10px;
    border-top: 1px solid #F1F5F9;
    font-size: 12px;
    line-height: 1.5;
    color: var(--ink-3);
    display: flex;
    gap: 6px;
  }
  .caveat-k {
    font-weight: 600;
    color: var(--ink-2);
    white-space: nowrap;
  }

  .picks-footer {
    margin-top: 22px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 13px 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px 18px;
    font-size: 13.5px;
    color: var(--ink-2);
  }
  .footer-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .ghost-btn {
    background: var(--surface-subtle);
    border: 1px solid var(--border-strong);
    color: var(--ink);
    padding: 6px 12px;
    border-radius: 7px;
    font-size: 12.5px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.12s ease;
  }
  .ghost-btn:hover { background: var(--accent); border-color: var(--accent); color: #FFFFFF; }

  /* Subtasks & Full Ledger Views */
  .sub-filter-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 18px;
  }
  .pill-btn {
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--ink-2);
    padding: 6px 12px;
    font-size: 13px;
    font-weight: 500;
    border-radius: 8px;
    cursor: pointer;
    box-shadow: var(--shadow-xs);
    transition: all 0.12s ease;
  }
  .pill-btn:hover { border-color: var(--border-strong); color: var(--ink); }
  .pill-btn.active {
    background: var(--accent);
    border-color: var(--accent);
    color: #FFFFFF;
  }

  .section-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow-xs);
    margin-bottom: 18px;
    overflow: hidden;
  }
  .section-card-head {
    padding: 14px 18px;
    border-bottom: 1px solid var(--border);
    background: var(--surface-subtle);
  }
  .section-title {
    margin: 0;
    font-size: 15px;
    font-weight: 650;
    color: var(--ink);
  }
  .section-desc {
    margin: 3px 0 0;
    font-size: 13px;
    color: var(--ink-3);
  }

  /* Toolbar Card for Full Ledger */
  .toolbar {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 14px 16px;
    box-shadow: var(--shadow-xs);
    margin-bottom: 14px;
    display: flex;
    flex-direction: column;
    gap: 11px;
  }
  .toolbar-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
  }
  .search-wrap {
    position: relative;
    flex: 1 1 260px;
    min-width: 220px;
  }
  .search-icon {
    position: absolute;
    left: 11px;
    top: 50%;
    transform: translateY(-50%);
    color: var(--ink-3);
    pointer-events: none;
  }
  .search-input {
    width: 100%;
    height: 36px;
    padding: 0 12px 0 34px;
    font-size: 13px;
    font-family: var(--font-sans);
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    border-radius: 8px;
    color: var(--ink);
    transition: border-color 0.12s ease, background 0.12s ease;
  }
  .search-input:focus {
    outline: none;
    background: var(--surface);
    border-color: var(--accent);
    box-shadow: 0 0 0 3px var(--accent-soft);
  }
  .select-ctrl {
    height: 36px;
    padding: 0 10px;
    font-size: 12.5px;
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    border-radius: 8px;
    color: var(--ink);
    font-family: var(--font-sans);
    cursor: pointer;
  }
  .select-ctrl:focus { outline: none; border-color: var(--accent); }

  .filter-pills {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    padding-top: 9px;
    border-top: 1px solid #F1F5F9;
  }
  .toggle-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 10px;
    border-radius: 99px;
    font-size: 12px;
    font-weight: 500;
    color: var(--ink-2);
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    cursor: pointer;
    user-select: none;
    transition: all 0.12s ease;
  }
  .toggle-chip:hover { border-color: var(--border-strong); color: var(--ink); }
  .toggle-chip.active {
    background: var(--accent-soft);
    border-color: var(--accent-border);
    color: var(--accent);
    font-weight: 600;
  }
  .toggle-chip input { position: absolute; opacity: 0; width: 1px; height: 1px; pointer-events: none; }
  .match-counter {
    margin-left: auto;
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--ink-3);
  }

  /* Data Table */
  .table-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow-xs);
    overflow: hidden;
  }
  .table-wrap { overflow-x: auto; }
  table.data-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
  }
  table.data-table th {
    text-align: left;
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    color: var(--ink-3);
    background: var(--surface-subtle);
    padding: 10px 12px;
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
  }
  table.data-table td {
    padding: 11px 12px;
    border-bottom: 1px solid #F1F5F9;
    vertical-align: top;
  }
  table.data-table tbody tr:last-child td { border-bottom: none; }
  table.data-table tbody tr:hover { background: #F8FAFC; }
  .td-check { width: 36px; text-align: center; }
  .td-check input { accent-color: var(--accent); cursor: pointer; width: 15px; height: 15px; margin-top: 2px; }
  .td-repo {
    font-family: var(--font-mono);
    font-size: 12.5px;
    font-weight: 600;
    max-width: 240px;
    word-break: break-word;
    overflow-wrap: anywhere;
  }
  .td-role {
    font-size: 12px;
    color: var(--ink-2);
    white-space: nowrap;
  }
  .td-meta {
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--ink);
    white-space: nowrap;
  }
  .td-note {
    color: var(--ink-2);
    min-width: 280px;
    line-height: 1.55;
    word-break: break-word;
    overflow-wrap: anywhere;
  }
  .sub-meta {
    display: block;
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--ink-3);
    margin-top: 4px;
    word-break: break-word;
    overflow-wrap: anywhere;
  }
  .load-more-row {
    text-align: center;
    padding: 14px;
    border-top: 1px solid var(--border);
    background: var(--surface-subtle);
    display: flex;
    justify-content: center;
    gap: 10px;
  }

  /* Audit View */
  .audit-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 14px;
    margin-bottom: 18px;
  }
  .audit-stat {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 16px 18px;
    box-shadow: var(--shadow-xs);
  }
  .audit-stat-k {
    font-size: 12px;
    font-weight: 500;
    color: var(--ink-3);
  }
  .audit-stat-v {
    font-family: var(--font-mono);
    font-size: 26px;
    font-weight: 700;
    color: var(--ink);
    margin-top: 4px;
    letter-spacing: -0.02em;
  }
  .bar-track {
    width: 160px;
    height: 7px;
    background: var(--surface-muted);
    border-radius: 99px;
    display: inline-block;
    vertical-align: middle;
    margin-right: 10px;
    overflow: hidden;
  }
  .bar-fill {
    height: 100%;
    background: var(--accent);
    border-radius: 99px;
  }
  .cmd-wrap {
    padding: 14px 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    background: #0F172A;
    color: #E2E8F0;
    font-family: var(--font-mono);
    font-size: 12.5px;
  }
  .cmd-text {
    white-space: pre-wrap;
    word-break: break-all;
  }
  .cmd-copy-btn {
    flex-shrink: 0;
    background: rgba(255, 255, 255, 0.1);
    color: #FFFFFF;
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 6px;
    padding: 5px 11px;
    font-family: var(--font-mono);
    font-size: 11.5px;
    cursor: pointer;
  }
  .cmd-copy-btn:hover { background: rgba(255, 255, 255, 0.2); }

  /* Floating Centered Pill Selection Dock (zero transform so CJK text stays pixel-crisp) */
  .dock {
    position: fixed;
    left: 0;
    right: 0;
    bottom: 18px;
    margin: 0 auto;
    width: min(900px, calc(100vw - 32px));
    background: #0F172A;
    color: #F8FAFC;
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 12px;
    padding: 11px 16px;
    box-shadow: var(--shadow-dock);
    display: none;
    z-index: 60;
  }
  .dock.visible {
    display: block;
  }
  .dock-inner {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px 16px;
  }
  .dock-info {
    font-family: var(--font-mono);
    font-size: 12px;
    color: #CBD5E1;
  }
  .dock-info strong { color: #FFFFFF; }
  .dock-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .dock-btn {
    background: #FFFFFF;
    color: #0F172A;
    border: none;
    padding: 6px 12px;
    font-family: var(--font-sans);
    font-size: 12px;
    font-weight: 600;
    border-radius: 7px;
    cursor: pointer;
  }
  .dock-btn:hover { background: #E2E8F0; }
  .dock-btn.secondary {
    background: #1E293B;
    color: #F1F5F9;
    border: 1px solid #334155;
  }
  .dock-btn.secondary:hover { background: #334155; color: #FFFFFF; }

  @media (max-width: 920px) {
    .pick-grid { grid-template-columns: 1fr; }
    .topbar-right { display: none; }
  }
  @media (max-width: 640px) {
    .topbar-inner { padding: 8px 14px; }
    .shell { padding: 14px 14px 104px; }
    .kpi-strip { width: 100%; }
    .kpi-cell { flex: 1; padding: 6px 8px; }
  }
</style>
</head>
<body>

<header class="topbar">
  <div class="topbar-inner">
    <div class="brand">
      <span class="brand-mark" aria-hidden="true">
        <svg width="14" height="14" viewBox="0 0 16 16" fill="none">
          <circle cx="8" cy="8" r="5.5" stroke="currentColor" stroke-width="1.6"/>
          <circle cx="8" cy="8" r="1.8" fill="currentColor"/>
          <path d="M8 0.8V3M8 13V15.2M0.8 8H3M13 8H15.2" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
        </svg>
      </span>
      <span class="brand-name">GitScope</span>
      <span class="session-pill" id="session-pill"></span>
    </div>

    <nav aria-label="视图切换">
      <ul class="nav-tabs" id="nav-tabs"></ul>
    </nav>

    <div class="topbar-right" id="topbar-right"></div>
  </div>
</header>

<div class="shell">
  <main id="view-root"></main>
</div>

<div class="dock" id="selection-dock">
  <div class="dock-inner">
    <div class="dock-info" id="dock-info"></div>
    <div class="dock-actions">
      <button class="dock-btn" id="btn-copy-checkout">复制稀疏检出命令</button>
      <button class="dock-btn secondary" id="btn-copy-pursue">复制定向追击命令</button>
      <button class="dock-btn secondary" id="btn-clear-sel">清空</button>
    </div>
  </div>
</div>

<script id="gh-ref-data" type="application/json">__PAYLOAD_JSON__</script>
<script>
(function () {
  const DATA = JSON.parse(document.getElementById("gh-ref-data").textContent);
  const ROLE_TEXT = {
    direct_peer: "直接对标",
    submodule_ref: "局部模块",
    cross_domain_ref: "跨界同构",
    library_block: "底层积木",
    qualified_backup: "长尾备查"
  };
  const LANG_COLORS = {
    "Python": "#3572A5",
    "C++": "#F34B7D",
    "C": "#555555",
    "Jupyter Notebook": "#DA5B0B",
    "TypeScript": "#3178C6",
    "JavaScript": "#EAB308",
    "Rust": "#CE422B",
    "Go": "#00ADD8",
    "Fortran": "#4D41B1",
    "Julia": "#A270BA",
    "MATLAB": "#E16737",
    "Shell": "#16A34A",
    "Java": "#B07219",
    "TeX": "#3D6117",
    "HTML": "#E34C26",
    "CUDA": "#3A4E3A"
  };

  const state = {
    tab: "picks",
    pickLens: (DATA.pick_lenses && DATA.pick_lenses.length) ? DATA.pick_lenses[0].id : "goal",
    pickLayout: "grid",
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

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function safeUrl(u) {
    const s = String(u || "");
    return /^https?:\/\//i.test(s) ? s : "#";
  }

  function fmtStars(n) {
    const num = Number(n || 0);
    return num >= 1000 ? num.toLocaleString("en-US") : String(num);
  }

  function pad2(n) {
    return n < 10 ? "0" + n : String(n);
  }

  function cleanTitle(rawTitle, sid) {
    let t = String(rawTitle || "GitHub 开源选型简报").trim();
    if (sid) {
      const escSid = sid.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      t = t.replace(new RegExp("\\s*[\\(（]" + escSid + "[\\)）]\\s*$"), "").trim();
    }
    return t;
  }

  function splitRepo(fullName) {
    const idx = String(fullName || "").indexOf("/");
    if (idx < 0) return { owner: "", name: String(fullName || "") };
    return { owner: fullName.slice(0, idx + 1), name: fullName.slice(idx + 1) };
  }

  function shortRepoName(fullName) {
    const parts = String(fullName || "").split("/");
    return parts.length > 1 ? parts[parts.length - 1] : fullName;
  }

  function renderLangBadge(lang) {
    const label = lang || "Docs";
    const color = LANG_COLORS[lang] || "#94A3B8";
    return '<span class="lang-item"><span class="lang-dot" style="background:' + color + '"></span>' + esc(label) + '</span>';
  }

  function renderTopbar() {
    const m = DATA.meta;
    document.getElementById("session-pill").textContent = m.session_id || "session";
    const convTxt = m.converged
      ? m.rounds + " 轮收敛 " + m.marginal_gain_pct + "%"
      : m.rounds + " 轮探索 " + m.marginal_gain_pct + "%";
    document.getElementById("topbar-right").innerHTML =
      '<span><span class="conv-dot"></span>' + esc(convTxt) + '</span>' +
      '<span>·</span>' +
      '<span>' + esc(m.generated_date) + '</span>';
  }

  function renderTabs() {
    const lensCnt = (DATA.pick_lenses && DATA.pick_lenses.length > 1)
      ? DATA.pick_lenses.length + "维"
      : DATA.picks.length;
    const tabs = [
      { id: "picks", label: "精选推荐", count: lensCnt },
      { id: "subtasks", label: "子任务矩阵", count: DATA.subtasks.length || DATA.meta.total_core },
      { id: "all", label: "全部候选台账", count: DATA.repos.length },
      { id: "audit", label: "召回审计", count: DATA.channels.length }
    ];
    const ul = document.getElementById("nav-tabs");
    ul.innerHTML = tabs.map(t =>
      '<li><button class="nav-tab ' + (state.tab === t.id ? "active" : "") + '" data-tab="' + t.id + '">' +
      esc(t.label) + '<span class="tab-count">' + esc(t.count) + '</span></button></li>'
    ).join("");
    ul.querySelectorAll(".nav-tab").forEach(btn => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });
  }

  function switchTab(tab) {
    if (!["picks", "subtasks", "all", "audit"].includes(tab)) tab = "picks";
    state.tab = tab;
    if (location.hash !== "#/" + tab) {
      history.replaceState(null, "", "#/" + tab);
    }
    renderTabs();
    renderView();
    window.scrollTo({ top: 0, behavior: "instant" });
  }

  function renderRiskTags(tags) {
    if (!tags || !tags.length) return "";
    return tags.map(t => '<span class="risk-tag">' + esc(t) + '</span>').join(" ");
  }

  function renderPicksView() {
    const m = DATA.meta;
    const lenses = (DATA.pick_lenses && DATA.pick_lenses.length)
      ? DATA.pick_lenses
      : [{ id: "goal", label: "目标综合", algorithm_tag: "目标精选", rationale: "", picks: DATA.picks || [] }];
    const activeLens = lenses.find(l => l.id === state.pickLens) || lenses[0];
    state.pickLens = activeLens.id;
    const activePicks = activeLens.picks || [];
    const uniqCnt = DATA.unique_curated_count || activePicks.length;

    const noteTxt = String(DATA.strategy_note || "").trim();
    const needsClamp = noteTxt.length > 135;
    const strategyHtml = noteTxt
      ? '<div class="strategy-row">' +
          '<span class="strategy-pill">选型思路</span>' +
          '<p class="strategy-body ' + (needsClamp && !state.strategyExpanded ? "clamped" : "") + '">' + esc(noteTxt) + '</p>' +
          (needsClamp
            ? '<button class="strategy-toggle" id="btn-toggle-strategy">' + (state.strategyExpanded ? "收起" : "展开") + '</button>'
            : '') +
        '</div>'
      : '';

    const heroHtml =
      '<section class="hero-band">' +
        '<div class="hero-top">' +
          '<div class="hero-title-wrap">' +
            '<h1 class="doc-title">' + esc(cleanTitle(m.title, m.session_id)) + '</h1>' +
          '</div>' +
          '<div class="kpi-strip">' +
            '<div class="kpi-cell"><span class="kpi-val">' + m.total_touched + '</span><span class="kpi-lbl">触达仓库</span></div>' +
            '<div class="kpi-cell"><span class="kpi-val">' + m.total_valuable + '</span><span class="kpi-lbl">合规保留</span></div>' +
            '<div class="kpi-cell"><span class="kpi-val accent">' + uniqCnt + '</span><span class="kpi-lbl">' + lenses.length + ' 维精选</span></div>' +
            '<div class="kpi-cell"><span class="kpi-val">' + m.marginal_gain_pct + '%</span><span class="kpi-lbl">第 ' + m.rounds + ' 轮收敛</span></div>' +
          '</div>' +
        '</div>' +
        strategyHtml +
      '</section>';

    let landscapeHtml = "";
    if (DATA.landscape_layers && DATA.landscape_layers.length) {
      const totalVal = Math.max(1, DATA.repos.length);
      const lCards = DATA.landscape_layers.map((ly, idx) => {
        const pct = Math.min(100, Math.max(5, Math.round((Number(ly.repo_count || 0) / totalVal) * 100)));
        const reps = (ly.representatives || []).slice(0, 2);
        const repsLine = reps.map(r => shortRepoName(r)).join(" · ");
        return (
          '<button type="button" class="layer-card landscape-jump" data-lidx="' + idx + '" title="' + esc(ly.layer_name + "：" + ly.summary) + '">' +
            '<div class="layer-top">' +
              '<span class="layer-name">' + esc(ly.layer_name) + '</span>' +
              '<span class="layer-count">' + esc(ly.repo_count) + '<small>仓</small></span>' +
            '</div>' +
            '<div class="layer-bar-track"><div class="layer-bar-fill" style="width:' + pct + '%"></div></div>' +
            '<div class="layer-summary">' + esc(ly.summary) + '</div>' +
            '<div class="layer-foot">' +
              '<span class="layer-reps-line" title="' + esc((ly.representatives || []).join(" · ")) + '">' + esc(repsLine || "查看全部") + '</span>' +
              '<span class="layer-arrow">查看 →</span>' +
            '</div>' +
          '</button>'
        );
      }).join("");
      landscapeHtml =
        '<div class="sec-head">' +
          '<h2 class="sec-title">全局分层汇总 <span class="sec-sub">共 ' + DATA.repos.length + ' 仓 · 点击任意分层直达明细</span></h2>' +
        '</div>' +
        '<section class="landscape-grid">' + lCards + '</section>';
    }

    const lensBarHtml = lenses.length > 1
      ? '<div class="lens-track" role="tablist" aria-label="推荐维度切换">' +
        lenses.map(ly =>
          '<button class="lens-btn ' + (ly.id === activeLens.id ? "active" : "") + '" data-lens="' + esc(ly.id) + '" role="tab" aria-selected="' + (ly.id === activeLens.id ? "true" : "false") + '">' +
            esc(ly.label) + '<span class="lens-cnt">' + (ly.picks ? ly.picks.length : 0) + '</span>' +
          '</button>'
        ).join("") + '</div>'
      : '';

    const layoutSwitchHtml =
      '<div class="layout-toggle" aria-label="卡片排版">' +
        '<button class="layout-btn ' + (state.pickLayout === "grid" ? "active" : "") + '" data-layout="grid">双列</button>' +
        '<button class="layout-btn ' + (state.pickLayout === "list" ? "active" : "") + '" data-layout="list">单列</button>' +
      '</div>';

    const lensMetaHtml = (activeLens.algorithm_tag || activeLens.rationale)
      ? '<div class="lens-meta-bar">' +
          (activeLens.algorithm_tag ? '<span class="lens-algo">推荐口径 · ' + esc(activeLens.algorithm_tag) + '</span>' : '') +
          '<span>' + esc(activeLens.rationale || "") + '</span>' +
        '</div>'
      : '';

    const extSvg =
      '<svg class="ext-icon" width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">' +
        '<path d="M3.5 2.5H9.5V8.5M9.2 2.8L2.8 9.2" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>' +
      '</svg>';

    const itemsHtml = activePicks.map(p => {
      const isSel = state.selected.has(p.repo);
      const rp = splitRepo(p.repo);
      const catBadge = p.category ? '<span class="cat-chip">' + esc(p.category) + '</span>' : '';
      let crossBadge = "";
      if (lenses.length > 1 && p.matched_lenses && p.matched_lenses.length >= 2) {
        crossBadge = '<span class="consensus-tag" title="' + esc("同时命中：" + p.matched_lenses.join(" / ")) + '">' +
          p.matched_lenses.length + ' 维共识</span>';
      } else if (lenses.length > 1 && activeLens.id !== "goal") {
        crossBadge = '<span class="unique-tag">本维独有</span>';
      }

      const pathsHtml = (p.takeaway_paths && p.takeaway_paths.length)
        ? '<div class="pick-paths-row"><span class="paths-lbl">重点看</span><div class="path-list">' +
          p.takeaway_paths.slice(0, 4).map(fp => '<span class="path-chip">' + esc(fp) + '</span>').join("") +
          '</div></div>'
        : '';

      const rawLic = String(p.license || "");
      const hideRawLic = !rawLic || rawLic.toUpperCase() === "NOASSERTION" || rawLic === "无协议";
      const metaBits = [
        renderLangBadge(p.lang),
        hideRawLic ? '' : '<span>' + esc(rawLic) + '</span>',
        p.pushed ? '<span>' + esc(p.pushed) + '</span>' : '',
        p.rank_signal ? '<span class="slot-inline">' + esc(p.rank_signal) + '</span>' : ''
      ].filter(Boolean).join('<span class="meta-sep">·</span>');

      return (
        '<article class="pick-card ' + (isSel ? "is-selected" : "") + '">' +
          '<div class="pick-top">' +
            '<div class="pick-badges">' +
              '<span class="pick-num">' + pad2(p.index) + '</span>' +
              catBadge +
              crossBadge +
            '</div>' +
            '<label class="pick-check-btn ' + (isSel ? "checked" : "") + '">' +
              '<input type="checkbox" class="repo-check" data-repo="' + esc(p.repo) + '" ' + (isSel ? "checked" : "") + ' />' +
              (isSel ? "✓ 已选检出" : "+ 检出") +
            '</label>' +
          '</div>' +
          '<div class="pick-repo-row">' +
            '<a class="pick-repo-link" href="' + safeUrl(p.url) + '" target="_blank" rel="noopener">' +
              '<span class="repo-owner">' + esc(rp.owner) + '</span>' +
              '<span class="repo-name">' + esc(rp.name) + '</span>' +
              extSvg +
            '</a>' +
            '<span class="star-pill"><span class="star-glyph">★</span>' + fmtStars(p.stars) + '</span>' +
          '</div>' +
          '<div class="pick-meta-line">' +
            metaBits +
            renderRiskTags(p.risk_tags) +
          '</div>' +
          '<p class="pick-fit">' + esc(p.fit_reason) + '</p>' +
          pathsHtml +
          '<div class="pick-caveat"><span class="caveat-k">注意</span><span>' + esc(p.caveat || "无明显硬伤，可按需借鉴。") + '</span></div>' +
        '</article>'
      );
    }).join("");

    const restCount = Math.max(0, DATA.repos.length - uniqCnt);
    const footerHtml =
      '<div class="picks-footer">' +
        '<span>其余 <strong>' + restCount + '</strong> 个合规仓库已完整归档至子页面（零盲丢保留全部 ' + DATA.repos.length + ' 仓）</span>' +
        '<div class="footer-actions">' +
          '<button class="ghost-btn" id="go-subtasks">按子任务浏览核心仓 (' + DATA.meta.total_core + ')</button>' +
          '<button class="ghost-btn" id="go-all">筛选全部候选台账 (' + DATA.repos.length + ')</button>' +
        '</div>' +
      '</div>';

    const root = document.getElementById("view-root");
    root.innerHTML =
      heroHtml +
      landscapeHtml +
      '<div class="sec-head">' +
        '<h2 class="sec-title">多维度精选推荐 <span class="sec-sub">' + lenses.length + ' 个算法视角 · 共覆盖 ' + uniqCnt + ' 个不重复精选仓</span></h2>' +
        layoutSwitchHtml +
      '</div>' +
      '<div class="picks-ctrl-row">' + lensBarHtml + '</div>' +
      lensMetaHtml +
      '<section class="pick-grid ' + (state.pickLayout === "list" ? "single-col" : "") + '">' + itemsHtml + '</section>' +
      footerHtml;

    bindCheckboxes(root, true);

    const btnStrat = document.getElementById("btn-toggle-strategy");
    if (btnStrat) {
      btnStrat.addEventListener("click", () => {
        state.strategyExpanded = !state.strategyExpanded;
        renderPicksView();
      });
    }
    root.querySelectorAll(".lens-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        state.pickLens = btn.dataset.lens;
        renderPicksView();
      });
    });
    root.querySelectorAll(".layout-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        state.pickLayout = btn.dataset.layout;
        renderPicksView();
      });
    });
    root.querySelectorAll(".landscape-jump").forEach(btn => {
      btn.addEventListener("click", () => {
        const ly = DATA.landscape_layers[Number(btn.dataset.lidx)];
        if (!ly) return;
        if (ly.filter_category) {
          state.category = ly.filter_category;
          state.q = "";
          state.tier = "all";
          switchTab("all");
        } else if (ly.filter_subtask) {
          state.subtaskFilter = ly.filter_subtask;
          switchTab("subtasks");
        } else {
          switchTab("all");
        }
      });
    });
    document.getElementById("go-subtasks").addEventListener("click", () => switchTab("subtasks"));
    document.getElementById("go-all").addEventListener("click", () => switchTab("all"));
  }

  function renderRepoTableRows(list) {
    return list.map(r => {
      const checked = state.selected.has(r.repo) ? "checked" : "";
      const stTags = r.subtasks && r.subtasks.length ? r.subtasks.join(", ") : "—";
      const pathsTxt = r.paths && r.paths.length ? "路径: " + r.paths.slice(0, 3).join(", ") : "";
      const chTxt = r.channels && r.channels.length ? "来源: " + r.channels.slice(0, 3).join(", ") : "";
      const subLine = [pathsTxt, chTxt].filter(Boolean).join(" · ");
      const rp = splitRepo(r.repo);
      return (
        '<tr>' +
          '<td class="td-check"><input type="checkbox" class="repo-check" data-repo="' + esc(r.repo) + '" ' + checked + ' aria-label="选择 ' + esc(r.repo) + '" /></td>' +
          '<td class="td-repo">' +
            '<a href="' + safeUrl(r.url) + '" target="_blank" rel="noopener"><span class="repo-owner">' + esc(rp.owner) + '</span>' + esc(rp.name) + '</a>' +
            (r.risk_tags && r.risk_tags.length ? '<div style="margin-top:5px;display:flex;gap:4px;flex-wrap:wrap">' + renderRiskTags(r.risk_tags) + '</div>' : '') +
          '</td>' +
          '<td class="td-role">' +
            '<div>' + esc(ROLE_TEXT[r.verdict] || r.verdict) + '</div>' +
            '<span class="sub-meta">' + esc(stTags) + '</span>' +
            (r.category ? '<div style="margin-top:4px"><span class="cat-chip">' + esc(r.category) + '</span></div>' : '') +
          '</td>' +
          '<td class="td-meta">' +
            '<div><span class="star-glyph">★</span>' + fmtStars(r.stars) + '</div>' +
            '<div class="sub-meta">' + renderLangBadge(r.lang) + '</div>' +
            '<span class="sub-meta">' + esc([r.license, r.pushed].filter(Boolean).join(" · ")) + '</span>' +
          '</td>' +
          '<td class="td-note">' + esc(r.note || r.desc) +
            (subLine ? '<span class="sub-meta">' + esc(subLine) + '</span>' : '') +
          '</td>' +
        '</tr>'
      );
    }).join("");
  }

  function renderSubtasksView() {
    const coreRepos = DATA.repos.filter(r => r.is_core);
    const subtasks = DATA.subtasks.length ? DATA.subtasks : [];
    const pills = [{ id: "ALL", label: "全部子任务 (" + coreRepos.length + ")" }].concat(
      subtasks.map(st => {
        const cnt = coreRepos.filter(r => r.subtasks.includes(st.id)).length;
        return { id: st.id, label: st.id + " · " + st.name.slice(0, 16) + " (" + cnt + ")" };
      })
    );
    const unmapped = coreRepos.filter(r => !r.subtasks || r.subtasks.length === 0);
    if (unmapped.length) {
      pills.push({ id: "UNMAPPED", label: "未挂子任务 (" + unmapped.length + ")" });
    }

    const pillsHtml = '<div class="sub-filter-bar">' + pills.map(p =>
      '<button class="pill-btn ' + (state.subtaskFilter === p.id ? "active" : "") + '" data-st="' + esc(p.id) + '">' +
      esc(p.label) + '</button>'
    ).join("") + '</div>';

    const blocks = [];
    const targetSubtasks = state.subtaskFilter === "ALL"
      ? subtasks
      : subtasks.filter(st => st.id === state.subtaskFilter);

    targetSubtasks.forEach(st => {
      const matched = coreRepos.filter(r => r.subtasks.includes(st.id));
      blocks.push(
        '<section class="section-card">' +
          '<div class="section-card-head">' +
            '<h2 class="section-title">' + esc(st.id + " · " + st.name) + ' <span class="tab-count">' + matched.length + '</span></h2>' +
            (st.description ? '<p class="section-desc">' + esc(st.description) + '</p>' : '') +
          '</div>' +
          (matched.length
            ? '<div class="table-wrap"><table class="data-table"><thead><tr>' +
              '<th></th><th>仓库</th><th>角色 / 分类</th><th>星标 / 协议</th><th>参考价值与路径</th>' +
              '</tr></thead><tbody>' + renderRepoTableRows(matched) + '</tbody></table></div>'
            : '<p class="section-desc" style="padding:16px 18px">当前子任务暂无挂载仓库。</p>') +
        '</section>'
      );
    });

    if ((state.subtaskFilter === "ALL" || state.subtaskFilter === "UNMAPPED") && unmapped.length) {
      blocks.push(
        '<section class="section-card">' +
          '<div class="section-card-head">' +
            '<h2 class="section-title">通用 / 未单独映射子任务的核心参考 <span class="tab-count">' + unmapped.length + '</span></h2>' +
          '</div>' +
          '<div class="table-wrap"><table class="data-table"><thead><tr>' +
          '<th></th><th>仓库</th><th>角色 / 分类</th><th>星标 / 协议</th><th>参考价值与路径</th>' +
          '</tr></thead><tbody>' + renderRepoTableRows(unmapped) + '</tbody></table></div>' +
        '</section>'
      );
    }

    const root = document.getElementById("view-root");
    root.innerHTML = pillsHtml + blocks.join("");
    root.querySelectorAll(".pill-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        state.subtaskFilter = btn.dataset.st;
        renderSubtasksView();
      });
    });
    bindCheckboxes(root, false);
  }

  function getFilteredLedger() {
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
        const hay = (
          r.repo + " " + (r.category || "") + " " + r.note + " " + r.desc + " " +
          (r.topics || []).join(" ") + " " + (r.channels || []).join(" ") + " " +
          (r.paths || []).join(" ")
        ).toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    if (state.sort === "stars") {
      list = list.slice().sort((a, b) => b.stars - a.stars);
    } else if (state.sort === "recent") {
      list = list.slice().sort((a, b) => String(b.pushed).localeCompare(String(a.pushed)));
    } else if (state.sort === "gem") {
      list = list.slice().sort((a, b) => a.stars - b.stars || b.rrf - a.rrf);
    }
    return list;
  }

  function renderLedgerView() {
    const root = document.getElementById("view-root");
    const catOpts = (DATA.categories || []).map(c =>
      '<option value="' + esc(c.name) + '"' + (state.category === c.name ? " selected" : "") + '>' +
      esc(c.name) + ' (' + c.count + ')</option>'
    ).join("");
    const catSelectHtml = (DATA.categories && DATA.categories.length)
      ? '<select id="ledger-cat" class="select-ctrl"><option value="all"' +
        (state.category === "all" ? " selected" : "") + '>全部 LLM 分类</option>' + catOpts + '</select>'
      : '';
    const searchSvg =
      '<svg class="search-icon" width="14" height="14" viewBox="0 0 16 16" fill="none" aria-hidden="true">' +
        '<circle cx="7" cy="7" r="4.8" stroke="currentColor" stroke-width="1.5"/>' +
        '<path d="M10.8 10.8L14.2 14.2" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>' +
      '</svg>';

    root.innerHTML =
      '<div class="toolbar">' +
        '<div class="toolbar-row">' +
          '<div class="search-wrap">' + searchSvg +
            '<input id="ledger-search" class="search-input" type="search" placeholder="按仓库名、分类、功能描述、路径或通道搜索…（快捷键 /）" value="' + esc(state.q) + '" />' +
          '</div>' +
          catSelectHtml +
          '<select id="ledger-tier" class="select-ctrl">' +
            '<option value="all"' + (state.tier === "all" ? " selected" : "") + '>全部等级 (' + DATA.repos.length + ')</option>' +
            '<option value="core"' + (state.tier === "core" ? " selected" : "") + '>核心精选 (' + DATA.meta.total_core + ')</option>' +
            '<option value="backup"' + (state.tier === "backup" ? " selected" : "") + '>长尾备查 (' + DATA.meta.total_backup + ')</option>' +
          '</select>' +
          '<select id="ledger-role" class="select-ctrl">' +
            '<option value="all"' + (state.role === "all" ? " selected" : "") + '>全部角色</option>' +
            '<option value="direct_peer"' + (state.role === "direct_peer" ? " selected" : "") + '>直接对标</option>' +
            '<option value="submodule_ref"' + (state.role === "submodule_ref" ? " selected" : "") + '>局部模块</option>' +
            '<option value="cross_domain_ref"' + (state.role === "cross_domain_ref" ? " selected" : "") + '>跨界同构</option>' +
            '<option value="library_block"' + (state.role === "library_block" ? " selected" : "") + '>底层积木</option>' +
            '<option value="qualified_backup"' + (state.role === "qualified_backup" ? " selected" : "") + '>长尾备查</option>' +
          '</select>' +
          '<select id="ledger-sort" class="select-ctrl">' +
            '<option value="default"' + (state.sort === "default" ? " selected" : "") + '>排序：综合推荐</option>' +
            '<option value="stars"' + (state.sort === "stars" ? " selected" : "") + '>排序：星标降序</option>' +
            '<option value="recent"' + (state.sort === "recent" ? " selected" : "") + '>排序：最近更新</option>' +
            '<option value="gem"' + (state.sort === "gem" ? " selected" : "") + '>排序：冷门低星优先</option>' +
          '</select>' +
        '</div>' +
        '<div class="filter-pills">' +
          '<label class="toggle-chip ' + (state.onlyLowStar ? "active" : "") + '"><input type="checkbox" id="f-lowstar" ' + (state.onlyLowStar ? "checked" : "") + ' /> 冷门 (&lt;50★)</label>' +
          '<label class="toggle-chip ' + (state.onlyZeroReadme ? "active" : "") + '"><input type="checkbox" id="f-zero" ' + (state.onlyZeroReadme ? "checked" : "") + ' /> 极简 / 无 README</label>' +
          '<label class="toggle-chip ' + (state.onlySnowball ? "active" : "") + '"><input type="checkbox" id="f-snow" ' + (state.onlySnowball ? "checked" : "") + ' /> 二跳滚雪球发现</label>' +
          '<label class="toggle-chip ' + (state.hideNoLicense ? "active" : "") + '"><input type="checkbox" id="f-lic" ' + (state.hideNoLicense ? "checked" : "") + ' /> 仅看明确协议</label>' +
          '<span id="ledger-match-count" class="match-counter"></span>' +
        '</div>' +
      '</div>' +
      '<div id="ledger-table-host"></div>';

    const syncChipClass = (id, checked) => {
      const el = document.getElementById(id);
      if (el && el.parentElement) el.parentElement.classList.toggle("active", checked);
    };

    const updateTable = () => {
      const filtered = getFilteredLedger();
      document.getElementById("ledger-match-count").textContent = "匹配 " + filtered.length + " / " + DATA.repos.length + " 仓";
      const slice = filtered.slice(0, state.ledgerLimit);
      const host = document.getElementById("ledger-table-host");
      if (!filtered.length) {
        host.innerHTML = '<div class="table-card" style="padding:28px;text-align:center;color:var(--ink-3)">没有符合当前筛选条件的仓库。</div>';
        return;
      }
      host.innerHTML =
        '<div class="table-card">' +
          '<div class="table-wrap"><table class="data-table"><thead><tr>' +
          '<th></th><th>仓库</th><th>角色 / 分类</th><th>星标 / 协议</th><th>参考说明与捕获来源</th>' +
          '</tr></thead><tbody>' + renderRepoTableRows(slice) + '</tbody></table></div>' +
          (filtered.length > slice.length
            ? '<div class="load-more-row">' +
              '<button class="pill-btn" id="btn-more">再加载 100 条（剩余 ' + (filtered.length - slice.length) + ' 条）</button>' +
              '<button class="pill-btn" id="btn-all-rows">展开全部 ' + filtered.length + ' 条</button></div>'
            : '') +
        '</div>';
      bindCheckboxes(host, false);
      const bMore = document.getElementById("btn-more");
      if (bMore) bMore.addEventListener("click", () => { state.ledgerLimit += 100; updateTable(); });
      const bAll = document.getElementById("btn-all-rows");
      if (bAll) bAll.addEventListener("click", () => { state.ledgerLimit = filtered.length; updateTable(); });
    };

    document.getElementById("ledger-search").addEventListener("input", e => { state.q = e.target.value; state.ledgerLimit = 100; updateTable(); });
    const catSel = document.getElementById("ledger-cat");
    if (catSel) catSel.addEventListener("change", e => { state.category = e.target.value; state.ledgerLimit = 100; updateTable(); });
    document.getElementById("ledger-tier").addEventListener("change", e => { state.tier = e.target.value; state.ledgerLimit = 100; updateTable(); });
    document.getElementById("ledger-role").addEventListener("change", e => { state.role = e.target.value; state.ledgerLimit = 100; updateTable(); });
    document.getElementById("ledger-sort").addEventListener("change", e => { state.sort = e.target.value; updateTable(); });
    document.getElementById("f-lowstar").addEventListener("change", e => { state.onlyLowStar = e.target.checked; syncChipClass("f-lowstar", e.target.checked); state.ledgerLimit = 100; updateTable(); });
    document.getElementById("f-zero").addEventListener("change", e => { state.onlyZeroReadme = e.target.checked; syncChipClass("f-zero", e.target.checked); state.ledgerLimit = 100; updateTable(); });
    document.getElementById("f-snow").addEventListener("change", e => { state.onlySnowball = e.target.checked; syncChipClass("f-snow", e.target.checked); state.ledgerLimit = 100; updateTable(); });
    document.getElementById("f-lic").addEventListener("change", e => { state.hideNoLicense = e.target.checked; syncChipClass("f-lic", e.target.checked); state.ledgerLimit = 100; updateTable(); });

    updateTable();
  }

  function renderAuditView() {
    const m = DATA.meta;
    const maxTouched = Math.max(1, ...DATA.channels.map(c => c.touched));
    const chRows = DATA.channels.map(c => {
      const pct = Math.round((c.touched / maxTouched) * 100);
      const hitRate = c.touched ? Math.round((c.valuable / c.touched) * 100) : 0;
      return (
        '<tr>' +
          '<td class="td-repo">' + esc(c.channel) + '</td>' +
          '<td class="td-meta"><span class="bar-track"><span class="bar-fill" style="width:' + pct + '%"></span></span>' + c.touched + '</td>' +
          '<td class="td-meta">' + c.valuable + '</td>' +
          '<td class="td-meta">' + hitRate + '%</td>' +
        '</tr>'
      );
    }).join("");

    const junkEntries = Object.entries(m.junk_breakdown || {});
    const junkStr = junkEntries.length
      ? junkEntries.map(([k, v]) => k + ": " + v).join(" · ")
      : "无";

    const pursueCmd = "gitscope pursue --session " + m.session_id + " --subtask S1 --seeds " +
      (DATA.picks.slice(0, 2).map(p => p.repo).join(",") || "owner/repo");

    document.getElementById("view-root").innerHTML =
      '<div class="audit-grid">' +
        '<div class="audit-stat"><div class="audit-stat-k">独立触达仓库</div><div class="audit-stat-v">' + m.total_touched + '</div></div>' +
        '<div class="audit-stat"><div class="audit-stat-k">100% 审阅非垃圾仓</div><div class="audit-stat-v">' + m.total_reviewed + '</div></div>' +
        '<div class="audit-stat"><div class="audit-stat-k">无损保留合格仓</div><div class="audit-stat-v">' + m.total_valuable + '</div></div>' +
        '<div class="audit-stat"><div class="audit-stat-k">硬红线剔除空壳/失效</div><div class="audit-stat-v">' + m.total_junk + '</div></div>' +
      '</div>' +
      '<section class="section-card">' +
        '<div class="section-card-head">' +
          '<h2 class="section-title">收敛与过滤判定</h2>' +
          '<p class="section-desc">' + esc(m.convergence_reason) + ' · 硬红线剔除明细：' + esc(junkStr) + '</p>' +
        '</div>' +
      '</section>' +
      '<section class="section-card">' +
        '<div class="section-card-head">' +
          '<h2 class="section-title">异构召回通道贡献</h2>' +
        '</div>' +
        '<div class="table-wrap"><table class="data-table"><thead><tr>' +
        '<th>通道名称</th><th>捕获独立仓</th><th>最终入选合格仓</th><th>有效率</th>' +
        '</tr></thead><tbody>' + chRows + '</tbody></table></div>' +
      '</section>' +
      '<section class="section-card">' +
        '<div class="section-card-head">' +
          '<h2 class="section-title">增量定向深挖指令</h2>' +
        '</div>' +
        '<div class="cmd-wrap">' +
          '<span class="cmd-text">' + esc(pursueCmd) + '</span>' +
          '<button class="cmd-copy-btn" id="btn-copy-audit-cmd">复制命令</button>' +
        '</div>' +
      '</section>';

    const copyAuditBtn = document.getElementById("btn-copy-audit-cmd");
    if (copyAuditBtn) {
      copyAuditBtn.addEventListener("click", function () { copyWithFeedback(this, pursueCmd); });
    }
  }

  function renderView() {
    if (state.tab === "picks") renderPicksView();
    else if (state.tab === "subtasks") renderSubtasksView();
    else if (state.tab === "all") renderLedgerView();
    else renderAuditView();
  }

  function bindCheckboxes(container, isCardView) {
    container.querySelectorAll(".repo-check").forEach(cb => {
      cb.addEventListener("change", () => {
        const repo = cb.dataset.repo;
        if (cb.checked) state.selected.add(repo);
        else state.selected.delete(repo);
        updateDock();
        if (isCardView) {
          renderPicksView();
        }
      });
    });
  }

  function updateDock() {
    const dock = document.getElementById("selection-dock");
    const n = state.selected.size;
    if (!n) {
      dock.classList.remove("visible");
      return;
    }
    dock.classList.add("visible");
    const list = Array.from(state.selected);
    const preview = list.slice(0, 3).join(", ") + (list.length > 3 ? " 等 " + list.length + " 仓" : "");
    document.getElementById("dock-info").innerHTML = "已选 <strong>" + n + "</strong> 仓：" + esc(preview);
  }

  function copyWithFeedback(btn, text) {
    const orig = btn.textContent;
    const done = () => {
      btn.textContent = "已复制";
      setTimeout(() => { btn.textContent = orig; }, 1400);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(() => {
        window.prompt("复制以下命令：", text);
      });
    } else {
      window.prompt("复制以下命令：", text);
    }
  }

  document.getElementById("btn-copy-checkout").addEventListener("click", function () {
    const repoMap = new Map(DATA.repos.map(r => [r.repo, r]));
    const cmds = Array.from(state.selected).map(name => {
      const r = repoMap.get(name);
      const paths = (r && r.paths && r.paths.length) ? r.paths.slice(0, 3).join(",") : "SKILL.md,README.md";
      return "gitscope checkout sparse --repo " + name + ' --paths "' + paths + '"';
    });
    copyWithFeedback(this, cmds.join("\n"));
  });

  document.getElementById("btn-copy-pursue").addEventListener("click", function () {
    const seeds = Array.from(state.selected).join(",");
    const cmd = "gitscope pursue --session " + DATA.meta.session_id + " --subtask S1 --seeds " + seeds;
    copyWithFeedback(this, cmd);
  });

  document.getElementById("btn-clear-sel").addEventListener("click", function () {
    state.selected.clear();
    updateDock();
    renderView();
  });

  window.addEventListener("hashchange", () => {
    const h = location.hash.replace(/^#\/?/, "");
    if (h && h !== state.tab) switchTab(h);
  });

  window.addEventListener("keydown", e => {
    if (e.key === "/" && state.tab === "all" && document.activeElement.tagName !== "INPUT") {
      e.preventDefault();
      const el = document.getElementById("ledger-search");
      if (el) el.focus();
    }
  });

  renderTopbar();
  const initHash = location.hash.replace(/^#\/?/, "");
  switchTab(["picks", "subtasks", "all", "audit"].includes(initHash) ? initHash : "picks");
})();
</script>
</body>
</html>
"""
