#!/usr/bin/env python3
"""Bundle d3 libraries into expense_sankey.html.

The generated HTML fetches ../data/all_purchases.csv at runtime, so it
contains no personal financial data and is safe to commit to version control.
"""
import os

APP_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Load bundled JS libraries ─────────────────────────────────────────────────
with open(os.path.join(APP_DIR, 'd3.v7.min.js')) as f:
    D3_JS = f.read()
with open(os.path.join(APP_DIR, 'd3-sankey.min.js')) as f:
    D3_SANKEY_JS = f.read()

# ── HTML ──────────────────────────────────────────────────────────────────────
HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>2025 Expense Sankey</title>
<script>__D3_JS__</script>
<script>__D3_SANKEY_JS__</script>
<!-- d3-sankey extends the global d3 object; load order matters -->
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --bg: #f5f7fa;
  --surface: #ffffff;
  --surface2: #f0f2f7;
  --border: rgba(0,0,0,0.07);
  --border-strong: rgba(0,0,0,0.13);
  --text-primary: #111827;
  --text-secondary: #6b7280;
  --text-muted: #9ca3af;
  --accent: #2563eb;
  --danger: #dc2626;
  --panel-w: 380px;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, sans-serif;
  background: var(--bg);
  color: var(--text-primary);
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
}

/* ── Header ── */
header {
  padding: 0 28px;
  height: 52px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  gap: 18px;
  flex-shrink: 0;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}
header h1 {
  font-size: 15px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.3px;
  white-space: nowrap;
}
header .divider {
  width: 1px;
  height: 18px;
  background: var(--border-strong);
}
header .subtitle {
  font-size: 12px;
  color: var(--text-secondary);
  font-weight: 500;
  white-space: nowrap;
}
header .hint {
  font-size: 11.5px;
  color: var(--text-muted);
  margin-left: auto;
  font-style: italic;
  white-space: nowrap;
}

.main {
  display: flex;
  flex: 1;
  overflow: hidden;
}

#chart-area {
  flex: 1;
  overflow: hidden;
  background: var(--bg);
}

#sankey-svg { width: 100%; height: 100%; display: block; }

/* ── Detail panel ── */
#detail-panel {
  width: 0;
  flex-shrink: 0;
  overflow: hidden;
  background: var(--surface);
  border-left: 1px solid var(--border);
  box-shadow: -4px 0 16px rgba(0,0,0,0.06);
  transition: width 0.28s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  flex-direction: column;
}
#detail-panel.open { width: var(--panel-w); }

.panel-header {
  padding: 20px 20px 16px;
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}
.panel-header-row {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}
.panel-cat-name {
  font-size: 14px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.35;
  flex: 1;
  padding-right: 10px;
  word-break: break-word;
  letter-spacing: -0.2px;
}
.panel-close {
  cursor: pointer;
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  color: var(--text-muted);
  line-height: 1;
  border: 1px solid var(--border-strong);
  border-radius: 6px;
  background: transparent;
  flex-shrink: 0;
  transition: background 0.15s, color 0.15s;
}
.panel-close:hover {
  background: var(--surface2);
  color: var(--text-primary);
}
.panel-stats {
  margin-top: 8px;
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}
.panel-stat-chip {
  display: inline-flex;
  align-items: center;
  background: var(--surface2);
  border: 1px solid var(--border);
  border-radius: 5px;
  padding: 2px 8px;
  font-size: 11px;
  font-weight: 500;
  color: var(--text-secondary);
}
.panel-stat-chip.amount {
  color: var(--text-primary);
  font-weight: 700;
  font-size: 12px;
}
.panel-color-bar {
  height: 3px;
  border-radius: 2px;
  margin-top: 14px;
  opacity: 0.7;
}

/* ── Transaction list ── */
.tx-list { overflow-y: auto; flex: 1; }
.tx-list::-webkit-scrollbar { width: 5px; }
.tx-list::-webkit-scrollbar-track { background: transparent; }
.tx-list::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 3px; }

.tx-item {
  padding: 10px 20px;
  border-bottom: 1px solid var(--border);
  transition: background 0.1s;
  cursor: default;
}
.tx-item:hover { background: var(--surface2); }
.tx-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
}
.tx-desc {
  font-size: 12px;
  color: var(--text-primary);
  flex: 1;
  line-height: 1.45;
  word-break: break-word;
  font-weight: 500;
}
.tx-amount {
  font-size: 12.5px;
  font-weight: 700;
  color: var(--danger);
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}
.tx-bot {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 3px;
}
.tx-date {
  font-size: 10.5px;
  color: var(--text-muted);
  font-weight: 400;
}
.tx-notes {
  font-size: 10.5px;
  color: var(--text-secondary);
  font-style: italic;
  max-width: 180px;
  text-align: right;
}

/* ── Sankey ── */
.sankey-link {
  fill: none;
  cursor: pointer;
  stroke-opacity: 0.45;
  transition: stroke-opacity 0.18s;
}
.sankey-link:hover { stroke-opacity: 0.75; }
.sankey-link.active { stroke-opacity: 0.75; }
.sankey-link.dimmed { stroke-opacity: 0.07; }

.sankey-node rect {
  cursor: pointer;
  transition: opacity 0.18s;
}
.sankey-node rect:hover { opacity: 0.82; }
.sankey-node.dimmed rect { opacity: 0.18; }
.sankey-node.dimmed text { opacity: 0.2; }

/* ── Tooltip ── */
.tooltip {
  position: fixed;
  background: rgba(17, 24, 39, 0.92);
  color: #f9fafb;
  padding: 8px 13px;
  border-radius: 8px;
  font-size: 12px;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, sans-serif;
  pointer-events: none;
  opacity: 0;
  transition: opacity 0.12s;
  white-space: nowrap;
  z-index: 100;
  line-height: 1.6;
  box-shadow: 0 4px 20px rgba(0,0,0,0.18);
}
</style>
</head>
<body>

<div class="tooltip" id="tooltip"></div>

<header>
  <h1>2025 Expenses</h1>
  <div class="divider"></div>
  <span class="subtitle" id="hdr-stats">Loading…</span>
  <span class="hint">Click any stream or category to see transactions</span>
</header>

<div class="main">
  <div id="chart-area">
    <svg id="sankey-svg"></svg>
  </div>
  <div id="detail-panel" role="complementary" aria-label="Transaction detail">
    <div class="panel-header">
      <div class="panel-header-row">
        <div class="panel-cat-name" id="panel-cat-name"></div>
        <button class="panel-close" id="close-btn" aria-label="Close panel">×</button>
      </div>
      <div class="panel-stats" id="panel-stats"></div>
      <div class="panel-color-bar" id="panel-color-bar"></div>
    </div>
    <div class="tx-list" id="tx-list"></div>
  </div>
</div>

<script>
'use strict';
// ── Constants ─────────────────────────────────────────────────────────────────
const SOURCE_ID   = '__source__';
const EVERYDAY_ID = '__everyday__';
const TRIPS_ID    = '__trips__';
const CSV_PATH    = '../data/all_purchases.csv';

// ── Runtime state (populated after CSV loads) ─────────────────────────────────
let TRANSACTIONS  = [];
let allCats = [], tripCats = [], everydayCats = [];
let grandTotal = 0, tripTotal = 0, everydayTotal = 0;
let colorFor = () => '#ccc';

function isTripCat(name) {
  return name.startsWith('Trip:') || name === 'Future Trip Purchases';
}

// ── Format helpers ─────────────────────────────────────────────────────────────
const fmt  = n => n.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const fmtK = n => n >= 1000 ? '$' + (n / 1000).toFixed(1) + 'k' : '$' + n.toFixed(0);
const pct  = n => ((n / grandTotal) * 100).toFixed(1) + '%';

// ── CSV loading ────────────────────────────────────────────────────────────────
async function loadData() {
  let text;
  try {
    const resp = await fetch(CSV_PATH);
    if (!resp.ok) throw new Error('HTTP ' + resp.status + ' loading ' + CSV_PATH);
    text = await resp.text();
  } catch (e) {
    if (location.protocol === 'file:') {
      throw new Error('Cannot load CSV via file:// — serve with HTTP, e.g.: python3 -m http.server 8787');
    }
    throw e;
  }
  const lines = text.split('\n');
  const hi = lines.findIndex(l => l.startsWith('Date,'));
  if (hi === -1) throw new Error('CSV header row "Date," not found in ' + CSV_PATH);
  const rows = d3.csvParse(lines.slice(hi).join('\n'));
  const txns = [];
  for (const row of rows) {
    const debit = (row['Debit'] || '').trim();
    if (!debit) continue;
    const amt = Math.round(parseFloat(debit) * 100) / 100;
    if (isNaN(amt) || amt <= 0) continue;
    const trip = (row['Trip'] || '').trim();
    const cat  = (row['Category'] || '').trim() || 'Other';
    txns.push({
      date:        (row['Date'] || '').trim(),
      description: (row['Description'] || '').trim(),
      amount:      amt,
      category:    trip || cat,
      notes:       (row['Notes'] || '').trim(),
    });
  }
  return txns;
}

// ── Aggregate & colour (runs after CSV loads) ──────────────────────────────────
function buildAggregates(transactions) {
  TRANSACTIONS = transactions;
  const catMap = new Map();
  for (const tx of TRANSACTIONS) {
    if (!catMap.has(tx.category)) catMap.set(tx.category, { total: 0, count: 0, txns: [] });
    const r = catMap.get(tx.category);
    r.total  += tx.amount;
    r.count  += 1;
    r.txns.push(tx);
  }
  allCats = Array.from(catMap.entries())
    .map(([name, r]) => ({
      name,
      total: Math.round(r.total * 100) / 100,
      count: r.count,
      txns:  r.txns.slice().sort((a, b) => b.amount - a.amount),
    }))
    .sort((a, b) => b.total - a.total);

  tripCats      = allCats.filter(c =>  isTripCat(c.name));
  everydayCats  = allCats.filter(c => !isTripCat(c.name));
  grandTotal    = allCats.reduce((s, c) => s + c.total, 0);
  tripTotal     = tripCats.reduce((s, c) => s + c.total, 0);
  everydayTotal = everydayCats.reduce((s, c) => s + c.total, 0);

  // ── Color palette — hue-range interpolation by group ──────────────────────
  const m = new Map();
  m.set(SOURCE_ID,   'hsl(50,  80%, 80%)');  // light yellow — total expenses trunk
  m.set(EVERYDAY_ID, 'hsl(20,  76%, 62%)');  // orange — warm child branch
  m.set(TRIPS_ID,    'hsl(175, 58%, 62%)');  // teal — cool child branch
  everydayCats.forEach((c, i) => {
    const t = everydayCats.length > 1 ? i / (everydayCats.length - 1) : 0;
    const hue = Math.round(4 + t * 36);   // 4 → 40  (red → orange)
    m.set(c.name, `hsl(${hue}, 78%, 70%)`);
  });
  tripCats.forEach((c, i) => {
    const t = tripCats.length > 1 ? i / (tripCats.length - 1) : 0;
    const hue = Math.round(135 + t * 90);  // 135 → 225  (green → teal → blue)
    m.set(c.name, `hsl(${hue}, 62%, 68%)`);
  });
  colorFor = name => m.get(name) || '#ccc';

  document.getElementById('hdr-stats').textContent =
    '$' + fmt(grandTotal) + ' total · ' + TRANSACTIONS.length + ' transactions · ' + allCats.length + ' categories';
}

// ── Build sankey graph data ───────────────────────────────────────────────────
function buildGraphData() {
  const nodes = [
    { id: SOURCE_ID,   name: 'Total Expenses' },
    { id: EVERYDAY_ID, name: 'Everyday Spending' },
    { id: TRIPS_ID,    name: 'Trips' },
    ...everydayCats.map(c => ({ id: c.name, name: c.name })),
    ...tripCats.map(c => ({ id: c.name, name: c.name })),
  ];

  const links = [
    { source: SOURCE_ID,   target: EVERYDAY_ID, value: everydayTotal, groupId: EVERYDAY_ID },
    { source: SOURCE_ID,   target: TRIPS_ID,    value: tripTotal,     groupId: TRIPS_ID    },
    ...everydayCats.map(c => ({ source: EVERYDAY_ID, target: c.name, value: c.total, groupId: c.name })),
    ...tripCats.map(c =>    ({ source: TRIPS_ID,    target: c.name, value: c.total, groupId: c.name })),
  ];

  return { nodes, links };
}

// ── State ─────────────────────────────────────────────────────────────────────
let selectedId = null;
let renderTimer = null;

// ── Main render ───────────────────────────────────────────────────────────────
const svgEl   = document.getElementById('sankey-svg');
const chartEl = document.getElementById('chart-area');
const svg     = d3.select(svgEl);

function render() {
  svg.selectAll('*').remove();

  const W = svgEl.clientWidth  || 800;
  const H = svgEl.clientHeight || 600;
  svg.attr('viewBox', '0 0 ' + W + ' ' + H);

  const PAD_L  = 155;
  const PAD_R  = 190;
  const PAD_V  = 14;
  const NODE_W = 22;
  const nCats  = allCats.length + 2; // +2 for intermediate nodes
  const nodePad = Math.max(3, Math.min(10, (H - PAD_V * 2) / nCats * 0.18));

  const sankey = d3.sankey()
    .nodeId(d => d.id)
    .nodeWidth(NODE_W)
    .nodePadding(nodePad)
    .nodeAlign(d3.sankeyLeft)
    .nodeSort(null)   // preserve input order: everyday cats before trip cats
    .extent([[PAD_L, PAD_V], [W - PAD_R, H - PAD_V]]);

  const gd = buildGraphData();
  const graph = sankey({
    nodes: gd.nodes.map(d => Object.assign({}, d)),
    links: gd.links.map(d => Object.assign({}, d)),
  });

  const root = svg.append('g');

  // ── Links ──
  root.append('g')
    .selectAll('.sankey-link')
    .data(graph.links)
    .join('path')
    .attr('class', d => {
      let cls = 'sankey-link';
      if (selectedId) {
        if (isLinkActive(d)) cls += ' active';
        else cls += ' dimmed';
      }
      return cls;
    })
    .attr('d', d3.sankeyLinkHorizontal())
    .attr('stroke', d => colorFor(d.groupId))
    .attr('stroke-width', d => Math.max(1, d.width))
    .on('mouseenter', onLinkEnter)
    .on('mousemove',  onMouseMove)
    .on('mouseleave', hideTip)
    .on('click', (e, d) => selectId(d.groupId));

  // ── Nodes ──
  const nodeG = root.append('g')
    .selectAll('.sankey-node')
    .data(graph.nodes)
    .join('g')
    .attr('class', d => {
      let cls = 'sankey-node';
      if (selectedId && !isNodeActive(d)) cls += ' dimmed';
      return cls;
    })
    .attr('transform', d => 'translate(' + d.x0 + ',' + d.y0 + ')');

  nodeG.append('rect')
    .attr('height', d => Math.max(1, d.y1 - d.y0))
    .attr('width',  d => d.x1 - d.x0)
    .attr('fill',   d => colorFor(d.id))
    .attr('rx', 3)
    .on('mouseenter', onNodeEnter)
    .on('mousemove',  onMouseMove)
    .on('mouseleave', hideTip)
    .on('click', (e, d) => { if (d.id !== SOURCE_ID) selectId(d.id); });

  // Source label — name + amount on one line
  nodeG.filter(d => d.id === SOURCE_ID).each(function(d) {
    const g = d3.select(this);
    const h = d.y1 - d.y0;
    const t = g.append('text')
      .attr('x', -10)
      .attr('y', h / 2 - 7)
      .attr('text-anchor', 'end')
      .attr('font-size', '13px')
      .attr('font-weight', '700')
      .attr('fill', '#111827');
    t.append('tspan').attr('x', -10).text('Total Expenses');
    t.append('tspan')
      .attr('x', -10)
      .attr('dy', '1.3em')
      .attr('font-weight', '400')
      .attr('font-size', '11.5px')
      .attr('fill', '#6b7280')
      .text('$' + fmt(grandTotal));
  });

  // Intermediate labels (Everyday / Trips) — name + amount on one line
  nodeG.filter(d => d.id === EVERYDAY_ID || d.id === TRIPS_ID).each(function(d) {
    const g = d3.select(this);
    const h = d.y1 - d.y0;
    const total = d.id === EVERYDAY_ID ? everydayTotal : tripTotal;
    const label = d.id === EVERYDAY_ID ? 'Everyday Spending' : 'Trips';
    const t = g.append('text')
      .attr('x', -10)
      .attr('y', h / 2 - 7)
      .attr('text-anchor', 'end')
      .attr('font-size', '12px')
      .attr('font-weight', '700')
      .attr('fill', '#111827');
    t.append('tspan').attr('x', -10).text(label);
    t.append('tspan')
      .attr('x', -10)
      .attr('dy', '1.3em')
      .attr('font-weight', '400')
      .attr('font-size', '11px')
      .attr('fill', '#6b7280')
      .text('$' + fmt(total));
  });

  // Category labels (right side) — standardised 11.5 px; hidden below MIN_H (hover tooltip covers it)
  nodeG.filter(d => d.id !== SOURCE_ID && d.id !== EVERYDAY_ID && d.id !== TRIPS_ID)
    .each(function(d) {
      const g = d3.select(this);
      const h = d.y1 - d.y0;
      const nodeW = d.x1 - d.x0;
      const cat = allCats.find(c => c.name === d.id);
      if (!cat) return;

      const MIN_H    = 16;
      const MAX_CHARS = 24;
      const label    = d.name.length > MAX_CHARS ? d.name.slice(0, MAX_CHARS) + '…' : d.name;
      const amtStr   = fmtK(cat.total);

      if (h >= MIN_H) {
        const t = g.append('text')
          .attr('x', nodeW + 8)
          .attr('y', h / 2)
          .attr('dominant-baseline', 'middle')
          .attr('font-size', '11.5px')
          .attr('font-weight', '500')
          .attr('fill', '#111827');
        t.append('tspan').text(label);
        t.append('tspan')
          .attr('dx', '0.4em')
          .attr('font-weight', '400')
          .attr('font-size', '10.5px')
          .attr('fill', '#9ca3af')
          .text(amtStr);
        t.append('title').text(d.name + '  ' + amtStr);
      }
      // h < MIN_H: no SVG text — the rect's onNodeEnter tooltip already shows name + amount on hover
    });
}

// ── Selection helpers ─────────────────────────────────────────────────────────
function isLinkActive(d) {
  if (!selectedId) return false;
  if (selectedId === EVERYDAY_ID) return d.source.id === EVERYDAY_ID || d.target.id === EVERYDAY_ID || d.source.id === SOURCE_ID;
  if (selectedId === TRIPS_ID)    return d.source.id === TRIPS_ID    || d.target.id === TRIPS_ID    || d.source.id === SOURCE_ID;
  return d.groupId === selectedId || d.target.id === selectedId;
}

function isNodeActive(d) {
  if (!selectedId) return true;
  if (d.id === SOURCE_ID) return true;
  if (selectedId === EVERYDAY_ID) return d.id === EVERYDAY_ID || !isTripCat(d.id) && d.id !== TRIPS_ID;
  if (selectedId === TRIPS_ID)    return d.id === TRIPS_ID    ||  isTripCat(d.id) && d.id !== EVERYDAY_ID;
  if (isTripCat(selectedId))      return d.id === TRIPS_ID    || d.id === selectedId;
  return d.id === EVERYDAY_ID || d.id === selectedId;
}

// ── Tooltip ───────────────────────────────────────────────────────────────────
const tipEl = document.getElementById('tooltip');

function showTip(event, html) {
  tipEl.innerHTML = html;
  tipEl.style.opacity = 1;
  moveTip(event);
}
function moveTip(event) {
  tipEl.style.left = (event.clientX + 14) + 'px';
  tipEl.style.top  = (event.clientY - 40) + 'px';
}
function hideTip() { tipEl.style.opacity = 0; }

function onLinkEnter(event, d) {
  if (d.groupId === EVERYDAY_ID || d.groupId === TRIPS_ID) return;
  const cat = allCats.find(c => c.name === d.groupId);
  if (!cat) return;
  showTip(event,
    '<strong>' + esc(d.groupId) + '</strong><br>' +
    '$' + fmt(d.value) + ' &nbsp;·&nbsp; ' + pct(d.value) + '<br>' +
    cat.count + ' transactions');
}

function onNodeEnter(event, d) {
  if (d.id === SOURCE_ID) {
    showTip(event, '<strong>Total Expenses</strong><br>$' + fmt(grandTotal) + '<br>' + TRANSACTIONS.length + ' transactions');
    return;
  }
  if (d.id === EVERYDAY_ID) {
    showTip(event, '<strong>Everyday Spending</strong><br>$' + fmt(everydayTotal) + ' &nbsp;·&nbsp; ' + pct(everydayTotal) + '<br>' + everydayCats.reduce((s,c)=>s+c.count,0) + ' transactions');
    return;
  }
  if (d.id === TRIPS_ID) {
    showTip(event, '<strong>Trips</strong><br>$' + fmt(tripTotal) + ' &nbsp;·&nbsp; ' + pct(tripTotal) + '<br>' + tripCats.reduce((s,c)=>s+c.count,0) + ' transactions');
    return;
  }
  const cat = allCats.find(c => c.name === d.id);
  if (!cat) return;
  showTip(event,
    '<strong>' + esc(d.name) + '</strong><br>' +
    '$' + fmt(cat.total) + ' &nbsp;·&nbsp; ' + pct(cat.total) + '<br>' +
    cat.count + ' transactions &nbsp;·&nbsp; click to expand');
}

function onMouseMove(event) { moveTip(event); }

// ── Detail panel ──────────────────────────────────────────────────────────────
const panel     = document.getElementById('detail-panel');
const closeBtn  = document.getElementById('close-btn');
const panelName = document.getElementById('panel-cat-name');
const panelStats = document.getElementById('panel-stats');
const panelBar  = document.getElementById('panel-color-bar');
const txList    = document.getElementById('tx-list');

function getGroupInfo(id) {
  if (id === EVERYDAY_ID) {
    return {
      displayName: 'Everyday Spending',
      total: everydayTotal,
      count: everydayCats.reduce((s, c) => s + c.count, 0),
      txns:  everydayCats.flatMap(c => c.txns).sort((a, b) => b.amount - a.amount),
      color: colorFor(EVERYDAY_ID),
    };
  }
  if (id === TRIPS_ID) {
    return {
      displayName: 'Trips',
      total: tripTotal,
      count: tripCats.reduce((s, c) => s + c.count, 0),
      txns:  tripCats.flatMap(c => c.txns).sort((a, b) => b.amount - a.amount),
      color: colorFor(TRIPS_ID),
    };
  }
  const cat = allCats.find(c => c.name === id);
  if (!cat) return null;
  return {
    displayName: id,
    total: cat.total,
    count: cat.count,
    txns:  cat.txns,
    color: colorFor(id),
  };
}

function selectId(id) {
  selectedId = id;
  render();

  const info = getGroupInfo(id);
  if (!info) return;

  panel.classList.add('open');
  panelName.textContent = info.displayName;
  panelBar.style.background = info.color;
  panelStats.innerHTML =
    '<span class="panel-stat-chip amount">$' + fmt(info.total) + '</span>' +
    '<span class="panel-stat-chip">' + info.count + ' transactions</span>' +
    '<span class="panel-stat-chip">' + pct(info.total) + ' of total</span>';

  txList.innerHTML = '';
  const frag = document.createDocumentFragment();
  for (const tx of info.txns) {
    const div = document.createElement('div');
    div.className = 'tx-item';
    div.innerHTML =
      '<div class="tx-top">' +
        '<span class="tx-desc">' + esc(tx.description) + '</span>' +
        '<span class="tx-amount">$' + tx.amount.toFixed(2) + '</span>' +
      '</div>' +
      '<div class="tx-bot">' +
        '<span class="tx-date">' + esc(tx.date) + '</span>' +
        (tx.notes ? '<span class="tx-notes">' + esc(tx.notes) + '</span>' : '') +
      '</div>';
    frag.appendChild(div);
  }
  txList.appendChild(frag);
}

closeBtn.addEventListener('click', () => {
  panel.classList.remove('open');
  selectedId = null;
  render();
});

// Click on SVG background to deselect
svgEl.addEventListener('click', e => {
  if (e.target === svgEl || e.target.tagName === 'svg') {
    panel.classList.remove('open');
    selectedId = null;
    render();
  }
});

// ── Escape HTML ───────────────────────────────────────────────────────────────
function esc(s) {
  return (s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

// ── Init ──────────────────────────────────────────────────────────────────────
loadData()
  .then(transactions => {
    buildAggregates(transactions);
    render();
    const ro = new ResizeObserver(() => {
      clearTimeout(renderTimer);
      renderTimer = setTimeout(render, 280);
    });
    ro.observe(chartEl);
  })
  .catch(err => {
    console.error(err);
    document.getElementById('hdr-stats').textContent = '\u26a0 ' + err.message;
  });
</script>
</body>
</html>"""

html = HTML.replace('__D3_JS__', D3_JS).replace('__D3_SANKEY_JS__', D3_SANKEY_JS)

out = os.path.join(APP_DIR, 'expense_sankey.html')
with open(out, 'w') as f:
    f.write(html)

print(f'Generated {out}')
print(f'  {len(html):,} bytes  |  no personal data embedded')
print(f'  CSV loaded at runtime from: ../data/all_purchases.csv')
