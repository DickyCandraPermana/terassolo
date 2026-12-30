#!/usr/bin/env python3
"""Generate standalone offline-ready interactive Knowledge Graph Explorer HTML
from docs/modeling/knowledge-graph.json.
"""
from __future__ import annotations

import json
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
KG_PATH = REPO_ROOT / "docs" / "modeling" / "knowledge-graph.json"
OUT_HTML = REPO_ROOT / "docs" / "modeling" / "kg-explorer.html"

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>TerasSolo: Knowledge Graph Explorer</title>
  <style>
    :root {
      --bg: #F7F5F0;
      --surface: #FFFFFF;
      --surface-alt: #EFECE4;
      --border: #E5DFD3;
      --text: #1C1917;
      --text-muted: #57534E;
      --primary: #B44C2E;
      --primary-hover: #963B22;
      --primary-soft: #FBF0EC;
      --amber: #B45309;
      --emerald: #2D6A4F;
      --rose: #BE123C;
      --canvas-grid: rgba(28, 25, 23, 0.05);
      --shadow: 0 4px 16px rgba(28, 25, 23, 0.06);
    }
    [data-theme="dark"] {
      --bg: #11100E;
      --surface: #1A1816;
      --surface-alt: #24211E;
      --border: #302C28;
      --text: #F5F2EB;
      --text-muted: #A8A29E;
      --primary: #E06D4B;
      --primary-hover: #EA8567;
      --primary-soft: rgba(224, 109, 75, 0.16);
      --amber: #F59E0B;
      --emerald: #52B788;
      --rose: #FB7185;
      --canvas-grid: rgba(168, 162, 158, 0.06);
      --shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
    }
    * { box-sizing: border-box; }
    html, body {
      margin: 0; padding: 0; height: 100%; overflow: hidden;
      font-family: "Plus Jakarta Sans", "Segoe UI", system-ui, -apple-system, sans-serif;
      background: var(--bg); color: var(--text);
    }
    .app {
      display: grid;
      grid-template-rows: 56px 46px 1fr;
      height: 100vh;
    }
    header {
      display: flex; align-items: center; justify-content: space-between;
      padding: 0 16px; background: var(--surface); border-bottom: 1px solid var(--border);
      gap: 12px;
    }
    .brand { display: flex; align-items: center; gap: 10px; font-weight: 800; font-size: 15px; }
    .brand-mark {
      width: 28px; height: 28px; border-radius: 8px; background: var(--primary);
      color: #fff; display: grid; place-items: center; font-size: 13px; font-weight: 800;
    }
    .stats {
      display: flex; align-items: center; gap: 8px; font-size: 12px;
      font-variant-numeric: tabular-nums; color: var(--text-muted);
    }
    .stat-pill {
      padding: 3px 9px; border-radius: 999px; background: var(--surface-alt);
      border: 1px solid var(--border); font-weight: 600;
    }
    .stat-pill.ok { color: var(--emerald); }
    .stat-pill.warn { color: var(--rose); }
    .controls { display: flex; align-items: center; gap: 8px; }
    .btn {
      height: 32px; padding: 0 11px; border-radius: 8px; border: 1px solid var(--border);
      background: var(--surface); color: var(--text); font-size: 12px; font-weight: 600;
      cursor: pointer; display: inline-flex; align-items: center; gap: 6px;
    }
    .btn:hover { border-color: var(--primary); color: var(--primary); }
    .btn.primary { background: var(--primary); color: #fff; border-color: var(--primary); }
    .btn.primary:hover { background: var(--primary-hover); color: #fff; }
    .btn.active { background: var(--primary-soft); border-color: var(--primary); color: var(--primary); }

    .toolbar {
      display: flex; align-items: center; gap: 8px; padding: 0 14px;
      background: var(--surface); border-bottom: 1px solid var(--border);
      overflow-x: auto; white-space: nowrap;
    }
    .search {
      height: 30px; width: 220px; padding: 0 10px; border-radius: 7px;
      border: 1px solid var(--border); background: var(--surface-alt); color: var(--text);
      font-size: 12px; outline: none;
    }
    .search:focus { border-color: var(--primary); }
    select.filter-select {
      height: 30px; padding: 0 8px; border-radius: 7px; border: 1px solid var(--border);
      background: var(--surface-alt); color: var(--text); font-size: 12px;
    }
    .chip {
      height: 26px; padding: 0 9px; border-radius: 999px; border: 1px solid var(--border);
      background: var(--surface-alt); color: var(--text-muted); font-size: 11px; font-weight: 700;
      cursor: pointer; display: inline-flex; align-items: center; gap: 5px;
    }
    .chip.on { color: var(--text); border-color: var(--primary); background: var(--surface); }
    .dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }

    .workspace {
      display: grid; grid-template-columns: 1fr 370px; min-height: 0; position: relative;
    }
    .canvas-wrap { position: relative; overflow: hidden; background: var(--bg); }
    canvas { display: block; width: 100%; height: 100%; cursor: grab; }
    canvas.dragging { cursor: grabbing; }

    .hud {
      position: absolute; left: 14px; bottom: 14px; display: flex; gap: 6px;
      background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
      padding: 6px; box-shadow: var(--shadow);
    }
    .preset-hud {
      position: absolute; left: 14px; top: 12px; display: flex; flex-wrap: wrap; gap: 6px;
    }
    .inspector {
      background: var(--surface); border-left: 1px solid var(--border);
      display: flex; flex-direction: column; min-height: 0; overflow: hidden;
    }
    .insp-head {
      padding: 14px 16px; border-bottom: 1px solid var(--border);
    }
    .insp-body {
      padding: 14px 16px; overflow-y: auto; flex: 1; font-size: 13px; line-height: 1.5;
    }
    .badge {
      display: inline-flex; align-items: center; gap: 5px; padding: 2px 8px;
      border-radius: 6px; font-size: 11px; font-weight: 700; text-transform: uppercase;
      letter-spacing: 0.02em;
    }
    .b-impl { background: rgba(5,150,105,0.14); color: var(--emerald); }
    .b-part { background: rgba(217,119,6,0.15); color: var(--amber); }
    .b-miss { background: rgba(225,29,72,0.14); color: var(--rose); }
    .b-cat  { background: var(--surface-alt); color: var(--text-muted); border: 1px solid var(--border); }
    .node-title { margin: 8px 0 4px; font-size: 16px; font-weight: 800; line-height: 1.3; }
    .section-lbl {
      font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;
      color: var(--text-muted); margin: 14px 0 6px;
    }
    .rel-list { display: flex; flex-direction: column; gap: 5px; }
    .rel-item {
      padding: 7px 9px; border-radius: 8px; border: 1px solid var(--border);
      background: var(--surface-alt); cursor: pointer; font-size: 12px;
      display: flex; align-items: center; justify-content: space-between; gap: 8px;
      text-align: left; color: var(--text); width: 100%;
    }
    .rel-item:hover { border-color: var(--primary); }
    .rel-type {
      font-size: 10px; font-weight: 700; color: var(--primary);
      background: var(--primary-soft); padding: 1px 6px; border-radius: 4px; flex-shrink: 0;
    }
    .meta-grid {
      display: grid; grid-template-columns: 1fr; gap: 6px;
      font-size: 12px; background: var(--surface-alt); padding: 10px; border-radius: 8px;
      border: 1px solid var(--border);
    }
    .meta-row strong { color: var(--text-muted); font-weight: 600; }
    .empty-state { color: var(--text-muted); font-size: 13px; }
    .node-list-mini { display: flex; flex-direction: column; gap: 4px; margin-top: 8px; }
    @media (max-width: 900px) {
      .workspace { grid-template-columns: 1fr; grid-template-rows: 1fr 280px; }
      .inspector { border-left: none; border-top: 1px solid var(--border); }
    }
  </style>
</head>
<body>
<div class="app">
  <header>
    <div class="brand">
      <div class="brand-mark">KG</div>
      <div>
        TerasSolo Knowledge Graph Explorer
        <span style="font-weight:500;color:var(--text-muted);font-size:12px;margin-left:6px;">Canonical Single Source of Truth</span>
      </div>
    </div>
    <div class="stats" id="statsBar"></div>
    <div class="controls">
      <button class="btn active" id="btnLayered" title="Tata letak kolom keterlacakan">Layered</button>
      <button class="btn" id="btnForce" title="Tata letak graf fisika">Force</button>
      <label class="btn" style="cursor:pointer;">
        Muat JSON
        <input type="file" id="fileInput" accept=".json" style="display:none;" />
      </label>
      <button class="btn" id="btnTheme">Tema</button>
    </div>
  </header>

  <div class="toolbar">
    <input class="search" id="searchInput" type="search" placeholder="Cari ID / nama (mis. GAP-01, FR-05, NL)..." />
    <select class="filter-select" id="statusFilter">
      <option value="all">Semua Status</option>
      <option value="implemented">Implemented</option>
      <option value="partial">Partial</option>
      <option value="missing">Missing / Planned</option>
      <option value="drift">Drift / Open Gap</option>
    </select>
    <div id="catChips" style="display:flex;gap:5px;align-items:center;"></div>
  </div>

  <div class="workspace">
    <div class="canvas-wrap" id="canvasWrap">
      <canvas id="graphCanvas"></canvas>
      <div class="preset-hud">
        <button class="btn active" data-preset="all">Semua Node</button>
        <button class="btn" data-preset="gaps">Jalur GAP Audit</button>
        <button class="btn" data-preset="nl">Alur NL Query (BP-02)</button>
        <button class="btn" data-preset="multirole">Alur Multi-Role (BP-05/06/07)</button>
      </div>
      <div class="hud">
        <button class="btn" id="btnZoomIn">+</button>
        <button class="btn" id="btnZoomOut">-</button>
        <button class="btn" id="btnFit">Fit Layar</button>
        <button class="btn" id="btnClearSel">Reset Pilihan</button>
      </div>
    </div>

    <aside class="inspector">
      <div class="insp-head" id="inspHead">
        <div style="font-size:12px;color:var(--text-muted);font-weight:700;">INSPEKTOR NODE & ANALISIS DAMPAK</div>
        <div class="node-title" style="font-size:14px;">Klik node mana saja pada graf</div>
      </div>
      <div class="insp-body" id="inspBody">
        <p class="empty-state">
          Pilih salah satu node di kanvas untuk melihat detail metadata, relasi masuk/keluar, dan menyorot rantai keterlacakan 2-hop (hulu ke hilir).
        </p>
        <div class="section-lbl">Daftar Cepat Celah Terbuka (GAP)</div>
        <div class="node-list-mini" id="gapQuickList"></div>
      </div>
    </aside>
  </div>
</div>

<script>
const EMBEDDED_KG = __EMBEDDED_KG__;

const CAT_META = {
  actors:                    { short: "ACT",  label: "Aktor",       col: 0, color: "#0F766E" },
  business_processes:        { short: "BP",   label: "Proses",      col: 1, color: "#0284C7" },
  functional_requirements:   { short: "FR",   label: "FR",          col: 2, color: "#059669" },
  non_functional_requirements:{ short: "NFR", label: "NFR",         col: 2, color: "#0D9488" },
  use_cases:                 { short: "UC",   label: "Use Case",    col: 3, color: "#2563EB" },
  api_endpoints:             { short: "API",  label: "REST API",    col: 4, color: "#7C3AED" },
  ui_views:                  { short: "UI",   label: "UI Screen",   col: 4, color: "#DB2777" },
  entities_postgresql:       { short: "PG",   label: "PostgreSQL",  col: 5, color: "#D97706" },
  entities_duckdb:           { short: "DUCK", label: "DuckDB",      col: 5, color: "#B45309" },
  test_cases:                { short: "TC",   label: "Test/KPI",    col: 6, color: "#16A34A" },
  gaps:                      { short: "GAP",  label: "Gap Audit",   col: 7, color: "#E11D48" }
};

let rawKG = EMBEDDED_KG;
let allNodes = [];
let allEdges = [];
let nodeMap = new Map();
let adjOut = new Map();
let adjIn = new Map();

let activeCats = new Set(Object.keys(CAT_META));
let statusMode = "all";
let searchTerm = "";
let presetMode = "all";
let layoutMode = "layered";
let selectedId = null;
let hoverId = null;
let highlightSet = null;

// Viewport transform
let cam = { x: 40, y: 40, scale: 0.72 };
let isPanning = false;
let dragNode = null;
let lastMouse = { x: 0, y: 0 };
let simSteps = 0;

const canvas = document.getElementById("graphCanvas");
const ctx = canvas.getContext("2d");

function normalizeStatus(n) {
  const s = String(n.status || n.code_status || n.severity || "").toLowerCase();
  if (s === "resolved" || s === "implemented") return "implemented";
  if (s.includes("partial") || s.includes("prototype")) return "partial";
  if (n._cat === "gaps" || s.includes("drift") || s.includes("open") || s.startsWith("p0")) return "drift";
  if (s.includes("missing") || s.includes("planned") || s.includes("proposed") || s.includes("not_")) return "missing";
  return "implemented";
}

function loadKG(kg) {
  rawKG = kg;
  allNodes = [];
  nodeMap = new Map();
  adjOut = new Map();
  adjIn = new Map();

  for (const [cat, arr] of Object.entries(kg.nodes || {})) {
    if (!Array.isArray(arr)) continue;
    for (const item of arr) {
      const n = {
        ...item,
        _cat: cat,
        _meta: CAT_META[cat] || { short: "NODE", label: cat, col: 3, color: "#64748B" },
        _label: item.name || item.title || item.path || item.table_name || item.id,
        _status: normalizeStatus({ ...item, _cat: cat }),
        x: 0, y: 0, vx: 0, vy: 0
      };
      allNodes.push(n);
      nodeMap.set(n.id, n);
      adjOut.set(n.id, []);
      adjIn.set(n.id, []);
    }
  }

  let broken = 0;
  allEdges = [];
  for (const e of (kg.edges || [])) {
    if (!nodeMap.has(e.source) || !nodeMap.has(e.target)) { broken++; continue; }
    allEdges.push(e);
    adjOut.get(e.source).push(e);
    adjIn.get(e.target).push(e);
  }

  const orphans = allNodes.filter(n => adjOut.get(n.id).length === 0 && adjIn.get(n.id).length === 0).length;
  document.getElementById("statsBar").innerHTML = `
    <span class="stat-pill">${allNodes.length} Node</span>
    <span class="stat-pill">${allEdges.length} Edge</span>
    <span class="stat-pill ${broken === 0 ? "ok" : "warn"}">${broken} Broken</span>
    <span class="stat-pill ${orphans === 0 ? "ok" : "warn"}">${orphans} Orphan</span>
  `;

  renderCatChips();
  renderGapQuickList();
  applyLayout();
  fitToScreen();
}

function getVisibleIds() {
  let base = new Set();
  if (presetMode === "gaps") {
    for (const n of allNodes) {
      if (n._cat === "gaps") {
        base.add(n.id);
        for (const e of adjIn.get(n.id)) base.add(e.source);
        for (const e of adjOut.get(n.id)) base.add(e.target);
      }
    }
  } else if (presetMode === "nl") {
    collectNeighborhood(["BP-02", "ACT-05", "GAP-01"], 2, base);
  } else if (presetMode === "multirole") {
    collectNeighborhood(["BP-05", "BP-06", "BP-07"], 2, base);
  } else {
    for (const n of allNodes) base.add(n.id);
  }

  const q = searchTerm.trim().toLowerCase();
  const out = new Set();
  for (const id of base) {
    const n = nodeMap.get(id);
    if (!activeCats.has(n._cat)) continue;
    if (statusMode !== "all" && n._status !== statusMode) continue;
    if (q) {
      const hay = `${n.id} ${n._label} ${n.description || ""} ${n._cat}`.toLowerCase();
      if (!hay.includes(q)) continue;
    }
    out.add(id);
  }
  return out;
}

function collectNeighborhood(seeds, hops, acc) {
  let frontier = new Set(seeds.filter(id => nodeMap.has(id)));
  frontier.forEach(id => acc.add(id));
  for (let h = 0; h < hops; h++) {
    const next = new Set();
    for (const id of frontier) {
      for (const e of (adjOut.get(id) || [])) { if (!acc.has(e.target)) { acc.add(e.target); next.add(e.target); } }
      for (const e of (adjIn.get(id) || [])) { if (!acc.has(e.source)) { acc.add(e.source); next.add(e.source); } }
    }
    frontier = next;
  }
}

function applyLayout() {
  if (layoutMode === "layered") {
    const cols = new Map();
    for (const n of allNodes) {
      const c = n._meta.col;
      if (!cols.has(c)) cols.set(c, []);
      cols.get(c).push(n);
    }
    const colGap = 270;
    const rowGap = 44;
    for (const [c, list] of cols.entries()) {
      const totalH = list.length * rowGap;
      list.forEach((n, idx) => {
        n.x = 120 + c * colGap;
        n.y = 80 + idx * rowGap - totalH / 2 + 520;
        n.vx = 0; n.vy = 0;
      });
    }
    simSteps = 0;
  } else {
    // Initialize near layered positions with jitter then run force steps
    allNodes.forEach((n, i) => {
      const angle = (i / allNodes.length) * Math.PI * 2;
      const r = 220 + (n._meta.col * 45);
      n.x = 900 + Math.cos(angle) * r + (Math.random() - 0.5) * 40;
      n.y = 550 + Math.sin(angle) * r + (Math.random() - 0.5) * 40;
      n.vx = 0; n.vy = 0;
    });
    simSteps = 140;
  }
}

function stepForce() {
  if (simSteps <= 0) return;
  simSteps--;
  const vis = getVisibleIds();
  const nodes = allNodes.filter(n => vis.has(n.id));
  const rep = 4800;
  for (let i = 0; i < nodes.length; i++) {
    const a = nodes[i];
    for (let j = i + 1; j < nodes.length; j++) {
      const b = nodes[j];
      let dx = a.x - b.x, dy = a.y - b.y;
      let d2 = dx * dx + dy * dy + 0.01;
      let d = Math.sqrt(d2);
      let f = rep / d2;
      let fx = (dx / d) * f, fy = (dy / d) * f;
      a.vx += fx; a.vy += fy;
      b.vx -= fx; b.vy -= fy;
    }
  }
  for (const e of allEdges) {
    if (!vis.has(e.source) || !vis.has(e.target)) continue;
    const a = nodeMap.get(e.source), b = nodeMap.get(e.target);
    const dx = b.x - a.x, dy = b.y - a.y;
    const d = Math.sqrt(dx * dx + dy * dy) || 1;
    const target = 165;
    const k = 0.035 * (d - target);
    const fx = (dx / d) * k, fy = (dy / d) * k;
    a.vx += fx; a.vy += fy;
    b.vx -= fx; b.vy -= fy;
  }
  for (const n of nodes) {
    if (n === dragNode) continue;
    n.vx = (n.vx + (900 - n.x) * 0.002) * 0.78;
    n.vy = (n.vy + (550 - n.y) * 0.002) * 0.78;
    n.x += n.vx; n.y += n.vy;
  }
}

function fitToScreen() {
  const vis = getVisibleIds();
  const nodes = allNodes.filter(n => vis.has(n.id));
  if (!nodes.length) return;
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  for (const n of nodes) {
    minX = Math.min(minX, n.x - 80); maxX = Math.max(maxX, n.x + 120);
    minY = Math.min(minY, n.y - 30); maxY = Math.max(maxY, n.y + 30);
  }
  const rect = canvas.getBoundingClientRect();
  const w = Math.max(1, maxX - minX), h = Math.max(1, maxY - minY);
  const scale = Math.min(1.15, Math.max(0.25, Math.min((rect.width - 80) / w, (rect.height - 90) / h)));
  cam.scale = scale;
  cam.x = (rect.width - w * scale) / 2 - minX * scale;
  cam.y = (rect.height - h * scale) / 2 - minY * scale;
}

function screenToWorld(sx, sy) {
  return { x: (sx - cam.x) / cam.scale, y: (sy - cam.y) / cam.scale };
}

function hitTest(wx, wy, vis) {
  for (let i = allNodes.length - 1; i >= 0; i--) {
    const n = allNodes[i];
    if (!vis.has(n.id)) continue;
    if (wx >= n.x - 74 && wx <= n.x + 74 && wy >= n.y - 16 && wy <= n.y + 16) return n;
  }
  return null;
}

function draw() {
  stepForce();
  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.getBoundingClientRect();
  if (canvas.width !== Math.round(rect.width * dpr) || canvas.height !== Math.round(rect.height * dpr)) {
    canvas.width = Math.round(rect.width * dpr);
    canvas.height = Math.round(rect.height * dpr);
  }
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const styles = getComputedStyle(document.documentElement);
  const bg = styles.getPropertyValue("--bg").trim();
  const surface = styles.getPropertyValue("--surface").trim();
  const border = styles.getPropertyValue("--border").trim();
  const textCol = styles.getPropertyValue("--text").trim();
  const mutedCol = styles.getPropertyValue("--text-muted").trim();
  const primary = styles.getPropertyValue("--primary").trim();

  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, rect.width, rect.height);

  ctx.save();
  ctx.translate(cam.x, cam.y);
  ctx.scale(cam.scale, cam.scale);

  const vis = getVisibleIds();

  // Column headers in layered mode
  if (layoutMode === "layered") {
    const colTitles = ["0. Aktor", "1. Proses Bisnis", "2. FR & NFR", "3. Use Case", "4. API & UI", "5. DB (PG & DuckDB)", "6. Test & KPI", "7. Gap Audit"];
    ctx.font = "700 12px 'Plus Jakarta Sans', system-ui, sans-serif";
    ctx.fillStyle = mutedCol;
    ctx.textAlign = "center";
    colTitles.forEach((t, idx) => {
      ctx.fillText(t, 120 + idx * 270, -140);
    });
  }

  // Draw edges
  for (const e of allEdges) {
    if (!vis.has(e.source) || !vis.has(e.target)) continue;
    const a = nodeMap.get(e.source), b = nodeMap.get(e.target);
    const isRel = selectedId && (e.source === selectedId || e.target === selectedId);
    const inChain = highlightSet && highlightSet.has(e.source) && highlightSet.has(e.target);
    ctx.beginPath();
    const midX = (a.x + b.x) / 2;
    ctx.moveTo(a.x, a.y);
    ctx.bezierCurveTo(midX, a.y, midX, b.y, b.x, b.y);
    if (isRel) {
      ctx.strokeStyle = e.type === "HAS_GAP" ? "#E11D48" : primary;
      ctx.lineWidth = 2.2;
      ctx.globalAlpha = 0.95;
    } else if (inChain) {
      ctx.strokeStyle = mutedCol;
      ctx.lineWidth = 1.3;
      ctx.globalAlpha = 0.55;
    } else {
      ctx.strokeStyle = border;
      ctx.lineWidth = 1;
      ctx.globalAlpha = selectedId ? 0.14 : 0.65;
    }
    ctx.stroke();
  }
  ctx.globalAlpha = 1;

  // Draw nodes as clean pill cards
  ctx.textBaseline = "middle";
  for (const n of allNodes) {
    if (!vis.has(n.id)) continue;
    const isSel = n.id === selectedId;
    const isHov = n.id === hoverId;
    const dimmed = highlightSet && !highlightSet.has(n.id);
    ctx.globalAlpha = dimmed ? 0.2 : 1;

    const w = 148, h = 30, r = 8;
    const x = n.x - w / 2, y = n.y - h / 2;

    ctx.beginPath();
    ctx.roundRect(x, y, w, h, r);
    ctx.fillStyle = isSel ? n._meta.color : surface;
    ctx.fill();
    ctx.lineWidth = isSel || isHov ? 2.2 : 1.1;
    ctx.strokeStyle = isSel || isHov ? n._meta.color : border;
    ctx.stroke();

    // Category dot
    ctx.beginPath();
    ctx.arc(x + 12, n.y, 4.5, 0, Math.PI * 2);
    ctx.fillStyle = isSel ? "#FFFFFF" : n._meta.color;
    ctx.fill();

    // ID + truncated label
    ctx.font = "700 11px 'Plus Jakarta Sans', system-ui, sans-serif";
    ctx.fillStyle = isSel ? "#FFFFFF" : textCol;
    ctx.textAlign = "left";
    const shortTxt = n.id + " " + (n._label.length > 13 ? n._label.slice(0, 12) + "…" : n._label);
    ctx.fillText(shortTxt, x + 22, n.y);
  }
  ctx.globalAlpha = 1;
  ctx.restore();
  requestAnimationFrame(draw);
}

function selectNode(id) {
  selectedId = id;
  if (!id || !nodeMap.has(id)) {
    highlightSet = null;
    document.getElementById("inspHead").innerHTML = `
      <div style="font-size:12px;color:var(--text-muted);font-weight:700;">INSPEKTOR NODE & ANALISIS DAMPAK</div>
      <div class="node-title" style="font-size:14px;">Klik node mana saja pada graf</div>`;
    document.getElementById("inspBody").innerHTML = `
      <p class="empty-state">Pilih salah satu node di kanvas untuk melihat detail metadata, relasi masuk/keluar, dan menyorot rantai keterlacakan 2-hop.</p>
      <div class="section-lbl">Daftar Cepat Celah Terbuka (GAP)</div>
      <div class="node-list-mini" id="gapQuickList"></div>`;
    renderGapQuickList();
    return;
  }

  highlightSet = new Set();
  collectNeighborhood([id], 2, highlightSet);
  const n = nodeMap.get(id);
  const statusCls = n._status === "implemented" ? "b-impl" : n._status === "partial" ? "b-part" : "b-miss";

  document.getElementById("inspHead").innerHTML = `
    <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
      <span class="badge b-cat">${n._meta.short} · ${n._meta.label}</span>
      <span class="badge ${statusCls}">${n.code_status || n.status || n.severity || n._status}</span>
    </div>
    <div class="node-title">${n.id}: ${escapeHtml(n._label)}</div>
  `;

  const outEdges = adjOut.get(id) || [];
  const inEdges = adjIn.get(id) || [];
  const extraKeys = Object.keys(n).filter(k => !k.startsWith("_") && !["id","name","title","description","code_status","x","y","vx","vy"].includes(k));

  let html = "";
  if (n.description) {
    html += `<p style="margin:0 0 10px;">${escapeHtml(String(n.description))}</p>`;
  }
  if (extraKeys.length) {
    html += `<div class="section-lbl">Atribut Metadata</div><div class="meta-grid">`;
    for (const k of extraKeys) {
      const val = typeof n[k] === "object" ? JSON.stringify(n[k]) : String(n[k]);
      html += `<div class="meta-row"><strong>${escapeHtml(k)}:</strong> ${escapeHtml(val)}</div>`;
    }
    html += `</div>`;
  }

  html += `<div class="section-lbl">Relasi Keluar / Hilir (${outEdges.length})</div><div class="rel-list">`;
  if (!outEdges.length) html += `<div class="empty-state">Tidak ada relasi keluar.</div>`;
  for (const e of outEdges) {
    const t = nodeMap.get(e.target);
    html += `<button class="rel-item" onclick="jumpToNode('${t.id}')">
      <span><strong>${t.id}</strong> ${escapeHtml(t._label)}</span>
      <span class="rel-type">${e.type}</span>
    </button>`;
  }
  html += `</div>`;

  html += `<div class="section-lbl">Relasi Masuk / Hulu (${inEdges.length})</div><div class="rel-list">`;
  if (!inEdges.length) html += `<div class="empty-state">Tidak ada relasi masuk.</div>`;
  for (const e of inEdges) {
    const s = nodeMap.get(e.source);
    html += `<button class="rel-item" onclick="jumpToNode('${s.id}')">
      <span><strong>${s.id}</strong> ${escapeHtml(s._label)}</span>
      <span class="rel-type">${e.type}</span>
    </button>`;
  }
  html += `</div>`;

  document.getElementById("inspBody").innerHTML = html;
}

window.jumpToNode = function(id) {
  const n = nodeMap.get(id);
  if (!n) return;
  activeCats.add(n._cat);
  renderCatChips();
  selectNode(id);
  const rect = canvas.getBoundingClientRect();
  cam.x = rect.width / 2 - n.x * cam.scale;
  cam.y = rect.height / 2 - n.y * cam.scale;
};

function renderGapQuickList() {
  const el = document.getElementById("gapQuickList");
  if (!el) return;
  const gaps = allNodes.filter(n => n._cat === "gaps");
  el.innerHTML = gaps.map(g => {
    const st = String(g.status || g.severity || "open").toUpperCase();
    const isRes = st === "RESOLVED";
    const bg = isRes ? "rgba(45,106,79,0.14)" : "rgba(190,18,60,0.14)";
    const fg = isRes ? "var(--emerald)" : "var(--rose)";
    return `
    <button class="rel-item" onclick="jumpToNode('${g.id}')">
      <span><strong>${g.id}</strong> ${escapeHtml(g._label)}</span>
      <span class="rel-type" style="background:${bg};color:${fg};">${escapeHtml(st)}</span>
    </button>
  `;
  }).join("");
}

function renderCatChips() {
  const wrap = document.getElementById("catChips");
  wrap.innerHTML = Object.entries(CAT_META).map(([k, m]) => {
    const on = activeCats.has(k);
    return `<button class="chip ${on ? "on" : ""}" data-cat="${k}">
      <span class="dot" style="background:${m.color}"></span>${m.short}
    </button>`;
  }).join("");
  wrap.querySelectorAll(".chip").forEach(btn => {
    btn.onclick = () => {
      const k = btn.dataset.cat;
      if (activeCats.has(k)) activeCats.delete(k); else activeCats.add(k);
      renderCatChips();
    };
  });
}

function escapeHtml(s) {
  return s.replace(/[&<>"']/g, c => ({ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }[c]));
}

// Mouse interactions
canvas.addEventListener("mousedown", e => {
  const rect = canvas.getBoundingClientRect();
  const w = screenToWorld(e.clientX - rect.left, e.clientY - rect.top);
  const hit = hitTest(w.x, w.y, getVisibleIds());
  lastMouse = { x: e.clientX, y: e.clientY };
  if (hit) {
    dragNode = hit;
    selectNode(hit.id);
  } else {
    isPanning = true;
    canvas.classList.add("dragging");
  }
});
window.addEventListener("mousemove", e => {
  const rect = canvas.getBoundingClientRect();
  if (dragNode) {
    dragNode.x += (e.clientX - lastMouse.x) / cam.scale;
    dragNode.y += (e.clientY - lastMouse.y) / cam.scale;
    lastMouse = { x: e.clientX, y: e.clientY };
    return;
  }
  if (isPanning) {
    cam.x += e.clientX - lastMouse.x;
    cam.y += e.clientY - lastMouse.y;
    lastMouse = { x: e.clientX, y: e.clientY };
    return;
  }
  const w = screenToWorld(e.clientX - rect.left, e.clientY - rect.top);
  const hit = hitTest(w.x, w.y, getVisibleIds());
  hoverId = hit ? hit.id : null;
  canvas.style.cursor = hit ? "pointer" : "grab";
});
window.addEventListener("mouseup", () => {
  dragNode = null; isPanning = false; canvas.classList.remove("dragging");
});
canvas.addEventListener("wheel", e => {
  e.preventDefault();
  const rect = canvas.getBoundingClientRect();
  const mx = e.clientX - rect.left, my = e.clientY - rect.top;
  const factor = e.deltaY < 0 ? 1.12 : 0.89;
  const newScale = Math.min(2.4, Math.max(0.2, cam.scale * factor));
  cam.x = mx - (mx - cam.x) * (newScale / cam.scale);
  cam.y = my - (my - cam.y) * (newScale / cam.scale);
  cam.scale = newScale;
}, { passive: false });

// Toolbar & HUD events
document.getElementById("searchInput").oninput = e => { searchTerm = e.target.value; };
document.getElementById("statusFilter").onchange = e => { statusMode = e.target.value; };
document.getElementById("btnZoomIn").onclick = () => { cam.scale = Math.min(2.4, cam.scale * 1.2); };
document.getElementById("btnZoomOut").onclick = () => { cam.scale = Math.max(0.2, cam.scale * 0.83); };
document.getElementById("btnFit").onclick = fitToScreen;
document.getElementById("btnClearSel").onclick = () => selectNode(null);

document.getElementById("btnLayered").onclick = () => {
  layoutMode = "layered";
  document.getElementById("btnLayered").classList.add("active");
  document.getElementById("btnForce").classList.remove("active");
  applyLayout(); fitToScreen();
};
document.getElementById("btnForce").onclick = () => {
  layoutMode = "force";
  document.getElementById("btnForce").classList.add("active");
  document.getElementById("btnLayered").classList.remove("active");
  applyLayout(); fitToScreen();
};

document.querySelectorAll("[data-preset]").forEach(btn => {
  btn.onclick = () => {
    presetMode = btn.dataset.preset;
    document.querySelectorAll("[data-preset]").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    fitToScreen();
  };
});

document.getElementById("fileInput").onchange = e => {
  const file = e.target.files?.[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = ev => {
    try { loadKG(JSON.parse(String(ev.target.result))); }
    catch (err) { alert("Gagal membaca JSON: " + err.message); }
  };
  reader.readAsText(file);
};

// Theme persistence (shared key with TerasSolo DESIGN.md)
function applyTheme(t) {
  document.documentElement.setAttribute("data-theme", t);
  localStorage.setItem("terassolo-theme", t);
}
applyTheme(localStorage.getItem("terassolo-theme") || "light");
document.getElementById("btnTheme").onclick = () => {
  const cur = document.documentElement.getAttribute("data-theme") || "light";
  applyTheme(cur === "dark" ? "light" : "dark");
};

// Try live fetch if served over HTTP, otherwise use embedded JSON immediately
loadKG(EMBEDDED_KG);
if (location.protocol.startsWith("http")) {
  fetch("./knowledge-graph.json").then(r => r.ok ? r.json() : null).then(d => { if (d) loadKG(d); }).catch(() => {});
}
requestAnimationFrame(draw);
</script>
</body>
</html>
"""


def main() -> None:
    kg_data = json.loads(KG_PATH.read_text(encoding="utf-8"))
    embedded = json.dumps(kg_data, ensure_ascii=False)
    html = HTML_TEMPLATE.replace("__EMBEDDED_KG__", embedded)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({OUT_HTML.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
