#!/usr/bin/env python3
"""Download REAL official brand SVGs from Simple Icons, build terassolo_3_2_arsitektur_sistem.html
with zero hand-invented logos, render terassolo_3_1 and terassolo_3_2 via Playwright (3x DPR),
save landscape PNG for PPTX and 90-degree CCW rotated portrait PNG for DOCX proposal.
"""
from __future__ import annotations

import pathlib
import re
import urllib.request
from PIL import Image
from playwright.sync_api import sync_playwright

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
FIG_DIR = REPO_ROOT / "docs" / "proposal" / "figures"
LOGOS_DIR = FIG_DIR / "brand_logos"

FIG_3_1_HTML = FIG_DIR / "terassolo_3_1_metode_pengembangan.html"
FIG_3_1_PNG = FIG_DIR / "terassolo_3_1_metode_pengembangan.png"

FIG_3_2_HTML = FIG_DIR / "terassolo_3_2_arsitektur_sistem.html"
FIG_3_2_LANDSCAPE_PNG = FIG_DIR / "terassolo_3_2_arsitektur_sistem_landscape.png"
FIG_3_2_ROTATED_PNG = FIG_DIR / "terassolo_3_2_arsitektur_sistem.png"

BRAND_SPECS: list[tuple[str, str]] = [
    ("react", "61DAFB"),
    ("typescript", "3178C6"),
    ("tailwindcss", "06B6D4"),
    ("maplibre", "396CB2"),
    ("fastapi", "009688"),
    ("python", "3776AB"),
    ("pydantic", "E92063"),
    ("duckdb", "FFF000"),
    ("postgresql", "4169E1"),
    ("sqlalchemy", "D71F00"),
    ("scikitlearn", "F7931E"),
    ("openstreetmap", "7EBC6F"),
    ("foursquare", "F94877"),
    ("googlegemini", "8E75B2"),
    ("jsonwebtokens", "0F172A"),
    ("uber", "0F172A"),
    ("docker", "2496ED"),
]


def fetch_brand_symbols() -> str:
    LOGOS_DIR.mkdir(parents=True, exist_ok=True)
    symbols: list[str] = []
    for slug, hex_color in BRAND_SPECS:
        url = f"https://cdn.simpleicons.org/{slug}/{hex_color}"
        svg_path = LOGOS_DIR / f"{slug}.svg"
        if not svg_path.exists():
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                svg_bytes = resp.read()
            svg_path.write_bytes(svg_bytes)
        raw_svg = svg_path.read_text(encoding="utf-8")
        # Extract viewBox and inner SVG elements cleanly
        m_vb = re.search(r'viewBox="([^"]+)"', raw_svg)
        vb = m_vb.group(1) if m_vb else "0 0 24 24"
        m_inner = re.search(r"<svg[^>]*>(.*)</svg>", raw_svg, re.S)
        assert m_inner, f"Could not parse SVG for {slug}"
        inner = m_inner.group(1).strip()
        # Strip <title> inside icon to prevent nested title interference
        inner = re.sub(r"<title>.*?</title>", "", inner, flags=re.S)
        # Ensure explicit fill on bare paths from Simple Icons
        inner = re.sub(r'<path(?![^>]*fill=)', f'<path fill="#{hex_color}"', inner)
        symbols.append(f'      <symbol id="brand-{slug}" viewBox="{vb}">{inner}</symbol>')
    print(f"Loaded {len(symbols)} real official brand SVGs from Simple Icons.")
    return "\n".join(symbols)


def build_html(brand_symbols: str) -> str:
    return f"""<!doctype html>
<html lang="id">
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Arsitektur dan Alur Data Sistem TerasSolo</title>
<style>
  :root {{
    --bg: #ffffff;
    --fg: #0f172a;
    --muted: #475569;
    --data-bg: #f0f9ff;
    --data-hd: #0369a1;
    --input-bg: #eff6ff;
    --input-hd: #1d4ed8;
    --process-bg: #f8fafc;
    --process-hd: #1e293b;
    --storage-bg: #f0fdfa;
    --storage-hd: #0f766e;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--fg);
    font: 14px/1.35 ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  }}
  main {{ width: 1500px; height: 990px; margin: 0; padding: 0; }}
  svg {{ width: 1500px; height: 990px; display: block; background: #ffffff; }}
  .title {{ font-size: 25px; font-weight: 700; fill: var(--fg); }}
  .subtitle {{ font-size: 14px; fill: var(--muted); }}
  .layer-hd {{ font-size: 13.6px; font-weight: 700; fill: #ffffff; }}
  .layer-sub {{ font-size: 11px; font-weight: 600; fill: #e2e8f0; }}
  .node-title {{ font-size: 14.4px; font-weight: 700; }}
  .node-title-sm {{ font-size: 13px; font-weight: 700; }}
  .node-body {{ font-size: 12px; fill: #1e293b; }}
  .node-body-sm {{ font-size: 11.2px; fill: #1e293b; }}
  .pill-txt {{ font-size: 12.6px; font-weight: 700; fill: #0f766e; }}
  .edge-lbl {{ font-size: 10.6px; font-weight: 700; }}
  .step-tag {{ font-size: 11.5px; font-weight: 700; fill: #ffffff; }}
  .footer-txt {{ font-size: 11.8px; fill: #334155; font-weight: 600; }}
  .chip-lbl {{ font-size: 9.8px; font-weight: 700; fill: #334155; }}
</style>
<main>
  <svg id="diagram" viewBox="0 0 1500 990" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Diagram Arsitektur dan Alur Data Sistem TerasSolo 4 Layer">
    <defs>
      <marker id="arr-dark" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#1e293b" />
      </marker>
      <marker id="arr-teal" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#0f766e" />
      </marker>
      <marker id="arr-blue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#1d4ed8" />
      </marker>
      <marker id="arr-sky" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#0369a1" />
      </marker>
      <marker id="arr-amber" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#d97706" />
      </marker>

      <!-- Minimal geometric UI glyphs -->
      <symbol id="ico-db" viewBox="0 0 24 24">
        <ellipse cx="12" cy="5.5" rx="8" ry="3.2" fill="none" stroke="currentColor" stroke-width="2" />
        <path d="M4 5.5v13c0 1.8 3.6 3.2 8 3.2s8-1.4 8-3.2v-13" fill="none" stroke="currentColor" stroke-width="2" />
        <path d="M4 12c0 1.8 3.6 3.2 8 3.2s8-1.4 8-3.2" fill="none" stroke="currentColor" stroke-width="1.8" />
      </symbol>
      <symbol id="ico-user" viewBox="0 0 36 36">
        <circle cx="18" cy="18" r="17" fill="#0f766e" />
        <circle cx="18" cy="13.5" r="5.5" fill="#ffffff" />
        <path d="M8.5 28.5c1.1-5.2 4.9-8 9.5-8s8.4 2.8 9.5 8" fill="#ffffff" />
      </symbol>
      <symbol id="ico-layers" viewBox="0 0 24 24">
        <path d="M12 3.5l9 4.7-9 4.7-9-4.7 9-4.7z" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" />
        <path d="M3 12.6l9 4.7 9-4.7" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" />
        <path d="M3 17l9 4.5 9-4.5" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" />
      </symbol>
      <symbol id="ico-chart" viewBox="0 0 24 24">
        <rect x="3.5" y="13" width="4" height="7.5" rx="1" fill="currentColor" />
        <rect x="10" y="8" width="4" height="12.5" rx="1" fill="currentColor" />
        <rect x="16.5" y="4" width="4" height="16.5" rx="1" fill="currentColor" />
      </symbol>
      <symbol id="ico-gear" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="3.4" fill="none" stroke="currentColor" stroke-width="2" />
        <path d="M12 2.5v2.4M12 19.1v2.4M4.6 4.6l1.7 1.7M17.7 17.7l1.7 1.7M2.5 12h2.4M19.1 12h2.4M4.6 19.4l1.7-1.7M17.7 6.3l1.7-1.7" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" />
        <circle cx="12" cy="12" r="6.8" fill="none" stroke="currentColor" stroke-width="1.6" />
      </symbol>
      <symbol id="ico-home" viewBox="0 0 24 24">
        <path d="M3.5 11.2L12 3.8l8.5 7.4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
        <path d="M6 10.2V20h12v-9.8" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" />
        <rect x="9.7" y="14" width="4.6" height="6" fill="currentColor" fill-opacity="0.2" stroke="currentColor" stroke-width="1.6" />
      </symbol>
      <symbol id="ico-list" viewBox="0 0 24 24">
        <rect x="4" y="3.5" width="16" height="17" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.9" />
        <path d="M8.2 8.8h7.6M8.2 12.5h7.6M8.2 16.2h5" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" />
      </symbol>

      <!-- Official Brand Logos from Simple Icons -->
{brand_symbols}
    </defs>

    <rect x="0" y="0" width="1500" height="990" fill="#ffffff" />

    <!-- Header -->
    <text x="750" y="37" text-anchor="middle" class="title">Arsitektur dan Alur Data Sistem TerasSolo (4 Layer)</text>
    <text x="750" y="61" text-anchor="middle" class="subtitle">Integrasi data geospasial Solo Raya, Dual-Database, Natural Language Query deterministik, dan WebGIS Multi-Role</text>

    <!-- LAYER BANDS -->
    <!-- LAYER 4 -->
    <rect x="24" y="84" width="308" height="848" rx="14" fill="var(--data-bg)" stroke="#38bdf8" stroke-width="2" stroke-dasharray="8 5" />
    <rect x="38" y="98" width="280" height="46" rx="8" fill="var(--data-hd)" />
    <rect x="46" y="106" width="30" height="30" rx="7" fill="#ffffff" />
    <use href="#brand-python" x="51" y="111" width="20" height="20" />
    <text x="192" y="117" text-anchor="middle" class="layer-hd">LAYER 4 — Data &amp; Pipeline</text>
    <text x="192" y="135" text-anchor="middle" class="layer-sub">Python • Uber H3 • Scikit-Learn</text>

    <!-- LAYER 3 -->
    <rect x="434" y="84" width="300" height="848" rx="14" fill="var(--input-bg)" stroke="#60a5fa" stroke-width="2" stroke-dasharray="8 5" />
    <rect x="448" y="98" width="272" height="46" rx="8" fill="var(--input-hd)" />
    <use href="#ico-db" x="459" y="110" width="22" height="22" style="color:#dbeafe" />
    <text x="594" y="117" text-anchor="middle" class="layer-hd">LAYER 3 — Dual-Database</text>
    <text x="594" y="135" text-anchor="middle" class="layer-sub">DuckDB Spatial &amp; PostgreSQL 16</text>

    <!-- LAYER 2 -->
    <rect x="852" y="84" width="264" height="848" rx="14" fill="var(--process-bg)" stroke="#64748b" stroke-width="2" stroke-dasharray="8 5" />
    <rect x="866" y="98" width="236" height="46" rx="8" fill="var(--process-hd)" />
    <rect x="874" y="106" width="30" height="30" rx="7" fill="#ffffff" />
    <use href="#brand-fastapi" x="879" y="111" width="20" height="20" />
    <text x="998" y="117" text-anchor="middle" class="layer-hd">LAYER 2 — Back-end API</text>
    <text x="998" y="135" text-anchor="middle" class="layer-sub">FastAPI • Python 3.12 • Pydantic</text>

    <!-- LAYER 1 -->
    <rect x="1208" y="84" width="268" height="848" rx="14" fill="var(--storage-bg)" stroke="#14b8a6" stroke-width="2" stroke-dasharray="8 5" />
    <rect x="1222" y="98" width="240" height="46" rx="8" fill="var(--storage-hd)" />
    <rect x="1230" y="106" width="30" height="30" rx="7" fill="#0f172a" />
    <use href="#brand-react" x="1235" y="111" width="20" height="20" />
    <text x="1356" y="117" text-anchor="middle" class="layer-hd">LAYER 1 — Web App</text>
    <text x="1356" y="135" text-anchor="middle" class="layer-sub">Multi-Role • React, MapLibre, Deck.gl</text>

    <!-- CONNECTORS -->
    <path d="M 178 494 L 178 524" fill="none" stroke="#0369a1" stroke-width="2.4" marker-end="url(#arr-sky)" />
    <path d="M 318 628 L 382 628 L 382 332 L 448 332" fill="none" stroke="#0369a1" stroke-width="2.5" stroke-linejoin="round" marker-end="url(#arr-sky)" />
    <path d="M 320 756 L 448 756" fill="none" stroke="#1d4ed8" stroke-width="2.5" marker-start="url(#arr-blue)" marker-end="url(#arr-blue)" />

    <path d="M 718 266 L 866 266" fill="none" stroke="#0f766e" stroke-width="2.5" marker-end="url(#arr-teal)" />
    <path d="M 718 446 L 792 446 L 792 480 L 866 480" fill="none" stroke="#0f766e" stroke-width="2.2" stroke-dasharray="6 4" stroke-linejoin="round" marker-end="url(#arr-teal)" />
    <path d="M 720 606 L 792 606 L 792 560 L 866 560" fill="none" stroke="#1d4ed8" stroke-width="2.4" stroke-linejoin="round" marker-start="url(#arr-blue)" marker-end="url(#arr-blue)" />
    <path d="M 720 782 L 866 782" fill="none" stroke="#1d4ed8" stroke-width="2.4" marker-start="url(#arr-blue)" marker-end="url(#arr-blue)" />

    <path d="M 1104 266 L 1222 266" fill="none" stroke="#1e293b" stroke-width="2.5" marker-start="url(#arr-dark)" marker-end="url(#arr-dark)" />
    <path d="M 1104 510 L 1222 510" fill="none" stroke="#d97706" stroke-width="2.5" marker-start="url(#arr-amber)" marker-end="url(#arr-amber)" />
    <path d="M 1104 752 L 1222 752" fill="none" stroke="#1e293b" stroke-width="2.5" marker-start="url(#arr-dark)" marker-end="url(#arr-dark)" />

    <path d="M 1342 840 L 1342 818" fill="none" stroke="#0f766e" stroke-width="2.1" marker-start="url(#arr-teal)" marker-end="url(#arr-teal)" />
    <path d="M 1456 876 L 1466 876 L 1466 254 L 1456 254" fill="none" stroke="#0f766e" stroke-width="1.6" stroke-dasharray="4 3" marker-end="url(#arr-teal)" />
    <path d="M 1466 510 L 1456 510" fill="none" stroke="#0f766e" stroke-width="1.6" stroke-dasharray="4 3" marker-end="url(#arr-teal)" />

    <!-- LAYER 4 NODES -->
    <rect x="40" y="158" width="276" height="104" rx="10" fill="#ffffff" stroke="#0f766e" stroke-width="1.9" />
    <rect x="52" y="167" width="26" height="26" rx="6" fill="#f0fdf4" stroke="#bbf7d0" />
    <use href="#brand-openstreetmap" x="56" y="171" width="18" height="18" />
    <rect x="82" y="167" width="26" height="26" rx="6" fill="#fff1f2" stroke="#fecdd3" />
    <use href="#brand-foursquare" x="86" y="171" width="18" height="18" />
    <text x="115" y="185" class="node-title-sm" fill="#0f766e">Data Spasial Open Source</text>
    <text x="178" y="211" text-anchor="middle" class="node-body">Overture Maps (POI, jalan, bangunan)</text>
    <text x="178" y="229" text-anchor="middle" class="node-body">Foursquare OS Places</text>
    <text x="178" y="247" text-anchor="middle" class="node-body">OpenStreetMap (&amp; sungai utama)</text>

    <rect x="40" y="276" width="276" height="100" rx="10" fill="#ffffff" stroke="#0f766e" stroke-width="1.9" />
    <rect x="52" y="285" width="28" height="28" rx="7" fill="#ccfbf1" />
    <use href="#ico-layers" x="56" y="289" width="20" height="20" style="color:#0f766e" />
    <text x="88" y="304" class="node-title-sm" fill="#0f766e">Regulasi &amp; Geoportal Solo</text>
    <text x="178" y="328" text-anchor="middle" class="node-body">RDTR Permukiman &amp; Halte BST</text>
    <text x="178" y="346" text-anchor="middle" class="node-body">Acuan Banjir BPBD Surakarta</text>
    <text x="178" y="364" text-anchor="middle" class="node-body">Perwali NSR No. 24/2024</text>

    <rect x="40" y="392" width="276" height="102" rx="10" fill="#ffffff" stroke="#0f766e" stroke-width="1.9" />
    <rect x="52" y="402" width="28" height="28" rx="7" fill="#ccfbf1" />
    <use href="#ico-chart" x="56" y="406" width="20" height="20" style="color:#0f766e" />
    <text x="88" y="421" class="node-title-sm" fill="#0f766e">Demografi &amp; Data Kurasi</text>
    <text x="178" y="445" text-anchor="middle" class="node-body">WorldPop 2025 &amp; VIIRS NTL 2025</text>
    <text x="178" y="463" text-anchor="middle" class="node-body">Anchor Landmarks Terkurasi</text>
    <text x="178" y="481" text-anchor="middle" class="node-body">100–150 Dummy Listing Properti</text>

    <rect x="40" y="528" width="276" height="386" rx="10" fill="#e0f2fe" stroke="#0369a1" stroke-width="2.1" />
    <use href="#ico-gear" x="52" y="538" width="22" height="22" style="color:#0c4a6e" />
    <text x="188" y="555" text-anchor="middle" class="node-title-sm" fill="#0c4a6e">Pipeline ETL &amp; Klasterisasi</text>

    <rect x="54" y="572" width="248" height="96" rx="8" fill="#ffffff" stroke="#0369a1" stroke-width="1.4" />
    <rect x="64" y="582" width="24" height="20" rx="5" fill="#0369a1" />
    <text x="76" y="596" text-anchor="middle" class="step-tag">A</text>
    <text x="96" y="597" class="node-title-sm" fill="#0c4a6e">Fusi &amp; Grid H3</text>
    <rect x="266" y="580" width="26" height="24" rx="5" fill="#f1f5f9" stroke="#cbd5e1" />
    <use href="#brand-uber" x="270" y="585" width="18" height="14" />
    <text x="64" y="619" class="node-body-sm">• Deduplikasi 25.333 POI Solo Raya</text>
    <text x="64" y="637" class="node-body-sm">• Agregasi 2.262 sel H3 Res-9</text>
    <text x="64" y="655" class="node-body-sm">• Jarak sungai &amp; 7 titik bottleneck</text>

    <rect x="54" y="684" width="248" height="100" rx="8" fill="#ffffff" stroke="#0369a1" stroke-width="1.4" />
    <rect x="64" y="694" width="24" height="20" rx="5" fill="#0369a1" />
    <text x="76" y="708" text-anchor="middle" class="step-tag">B</text>
    <text x="96" y="709" class="node-title-sm" fill="#0c4a6e">Seeding &amp; Kurasi</text>
    <rect x="266" y="692" width="26" height="24" rx="5" fill="#fef2f2" stroke="#fecaca" />
    <use href="#brand-sqlalchemy" x="270" y="696" width="18" height="16" />
    <text x="64" y="731" class="node-body-sm">• Bersihkan geocoding noise</text>
    <text x="64" y="749" class="node-body-sm">• Impor dummy listing ke</text>
    <text x="64" y="767" class="node-body-sm">  PostgreSQL (Alembic seeder)</text>

    <rect x="54" y="800" width="248" height="98" rx="8" fill="#ffffff" stroke="#0369a1" stroke-width="1.4" />
    <rect x="64" y="810" width="24" height="20" rx="5" fill="#0369a1" />
    <text x="76" y="824" text-anchor="middle" class="step-tag">C</text>
    <text x="96" y="825" class="node-title-sm" fill="#0c4a6e">Klasterisasi K-Means</text>
    <rect x="266" y="808" width="26" height="24" rx="5" fill="#fff7ed" stroke="#fed7aa" />
    <use href="#brand-scikitlearn" x="269" y="811" width="20" height="18" />
    <text x="64" y="847" class="node-body-sm">• 5 karakter kawasan (k = 5)</text>
    <text x="64" y="865" class="node-body-sm">• Evaluasi Silhouette &amp; DBI</text>
    <text x="64" y="883" class="node-body-sm">• Bobot 5 pilar skor aditif</text>

    <!-- LAYER 3 NODES -->
    <rect x="450" y="162" width="268" height="346" rx="11" fill="#ffffff" stroke="#0f766e" stroke-width="2.3" />
    <rect x="462" y="174" width="244" height="54" rx="8" fill="#f0fdfa" stroke="#5eead4" stroke-width="1.3" />
    <circle cx="489" cy="201" r="19" fill="#0f172a" />
    <use href="#brand-duckdb" x="477" y="189" width="24" height="24" />
    <text x="516" y="198" class="node-title" fill="#0f766e">DuckDB Spatial</text>
    <text x="516" y="216" class="node-body-sm" fill="#115e59" font-weight="600">Analitik • Read-Only API</text>
    <use href="#ico-db" x="676" y="190" width="21" height="21" style="color:#0f766e" />

    <text x="468" y="254" class="node-body" font-weight="700" fill="#0f766e">Tabel Analitik Kawasan:</text>
    <text x="468" y="277" class="node-body">• h3_cells (atribut &amp; risiko banjir)</text>
    <text x="468" y="299" class="node-body">• poi_entities (fasilitas gabungan)</text>
    <text x="468" y="321" class="node-body">• official_roads &amp; admin_boundary</text>
    <text x="468" y="343" class="node-body">• bottleneck_points (7 simpul)</text>
    <line x1="468" y1="364" x2="700" y2="364" stroke="#cbd5e1" stroke-width="1.2" />
    <text x="468" y="390" class="node-body" font-weight="700" fill="#0f766e">Metrik &amp; Referensi:</text>
    <text x="468" y="413" class="node-body">• cluster_metrics (K-Means k = 5)</text>
    <text x="468" y="435" class="node-body">• Indikasi biaya &amp; jarak sungai</text>
    <text x="468" y="457" class="node-body">• Profil demografi WorldPop/VIIRS</text>
    <text x="468" y="488" class="node-body-sm" fill="#475569" font-style="italic">Diakses cepat tanpa beban tulis API</text>

    <rect x="450" y="544" width="268" height="370" rx="11" fill="#ffffff" stroke="#1d4ed8" stroke-width="2.3" />
    <rect x="462" y="556" width="244" height="54" rx="8" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.3" />
    <circle cx="489" cy="583" r="19" fill="#ffffff" stroke="#bfdbfe" stroke-width="1.2" />
    <use href="#brand-postgresql" x="476" y="570" width="26" height="26" />
    <text x="516" y="580" class="node-title" fill="#1d4ed8">PostgreSQL 16</text>
    <text x="516" y="598" class="node-body-sm" fill="#1e40af" font-weight="600">Transaksional • Alembic</text>
    <rect x="668" y="570" width="28" height="26" rx="6" fill="#fef2f2" stroke="#fecaca" />
    <use href="#brand-sqlalchemy" x="673" y="574" width="18" height="18" />

    <text x="468" y="636" class="node-body" font-weight="700" fill="#1d4ed8">Data Properti &amp; Anchor:</text>
    <text x="468" y="659" class="node-body">• property_listings (dummy aktif)</text>
    <text x="468" y="681" class="node-body">• anchor_landmarks (terkurasi)</text>
    <text x="468" y="703" class="node-body">• lead_clicks (log minat kontak)</text>
    <line x1="468" y1="724" x2="700" y2="724" stroke="#cbd5e1" stroke-width="1.2" />
    <text x="468" y="750" class="node-body" font-weight="700" fill="#1d4ed8">Akun Multi-Role:</text>
    <text x="468" y="773" class="node-body">• users (role: user / agent / admin)</text>
    <text x="468" y="795" class="node-body">• Favorit &amp; perbandingan kandidat</text>
    <text x="468" y="817" class="node-body">• Status moderasi &amp; terjual/tersewa</text>
    <text x="468" y="858" class="node-body-sm" fill="#475569" font-style="italic">Isolasi hak akses berbasis JWT</text>
    <rect x="468" y="874" width="232" height="26" rx="6" fill="#eff6ff" stroke="#bfdbfe" />
    <use href="#brand-docker" x="480" y="879" width="16" height="16" />
    <text x="502" y="891" class="chip-lbl">Containerized via Docker Compose</text>

    <!-- LAYER 2 NODES -->
    <rect x="868" y="166" width="232" height="200" rx="10" fill="#ffffff" stroke="#334155" stroke-width="2" />
    <rect x="880" y="178" width="208" height="38" rx="7" fill="#f1f5f9" />
    <rect x="888" y="185" width="24" height="24" rx="6" fill="#ffffff" stroke="#cbd5e1" />
    <use href="#brand-fastapi" x="892" y="189" width="16" height="16" />
    <text x="998" y="202" text-anchor="middle" class="node-title" fill="#1e293b">Layanan Spasial</text>
    <text x="984" y="242" text-anchor="middle" class="node-body">Skor aditif (50 + Σkontribusi)</text>
    <text x="984" y="265" text-anchor="middle" class="node-body">Multi-anchor decay (≤ 4 titik)</text>
    <text x="984" y="288" text-anchor="middle" class="node-body">Deteksi banjir &amp; bottleneck rute</text>
    <text x="984" y="311" text-anchor="middle" class="node-body">Alternatif nyaman (&lt; 1,5 km)</text>
    <text x="984" y="344" text-anchor="middle" class="node-body-sm" fill="#0f766e" font-weight="700">GET read-only (&lt; 100 ms)</text>

    <rect x="868" y="422" width="232" height="200" rx="10" fill="#fffbeb" stroke="#d97706" stroke-width="2.1" />
    <rect x="880" y="434" width="208" height="38" rx="7" fill="#fef3c7" />
    <rect x="886" y="441" width="24" height="24" rx="6" fill="#ffffff" stroke="#fde68a" />
    <use href="#brand-googlegemini" x="890" y="445" width="16" height="16" />
    <rect x="1058" y="441" width="24" height="24" rx="6" fill="#ffffff" stroke="#fbcfe8" />
    <use href="#brand-pydantic" x="1062" y="445" width="16" height="16" />
    <text x="984" y="458" text-anchor="middle" class="node-title-sm" fill="#92400e">LLM Query Parser</text>
    <text x="984" y="498" text-anchor="middle" class="node-body">Teks bebas → JSON Pydantic</text>
    <text x="984" y="521" text-anchor="middle" class="node-body">Fallback parser deterministik</text>
    <text x="984" y="544" text-anchor="middle" class="node-body">Constraint relaxation otomatis</text>
    <text x="984" y="567" text-anchor="middle" class="node-body">Query deterministik ke DB</text>
    <text x="984" y="600" text-anchor="middle" class="node-body-sm" fill="#b45309" font-weight="700">0% Halusinasi (&lt; 3 dtk)</text>

    <rect x="868" y="678" width="232" height="196" rx="10" fill="#ffffff" stroke="#334155" stroke-width="2" />
    <rect x="880" y="690" width="208" height="38" rx="7" fill="#f1f5f9" />
    <rect x="888" y="697" width="24" height="24" rx="6" fill="#ffffff" stroke="#cbd5e1" />
    <use href="#brand-jsonwebtokens" x="892" y="701" width="16" height="16" />
    <text x="998" y="714" text-anchor="middle" class="node-title" fill="#1e293b">Auth &amp; Listing API</text>
    <text x="984" y="754" text-anchor="middle" class="node-body">JWT multi-role (3 peran)</text>
    <text x="984" y="777" text-anchor="middle" class="node-body">CRUD dummy listing agen</text>
    <text x="984" y="800" text-anchor="middle" class="node-body">Moderasi listing &amp; anchor</text>
    <text x="984" y="823" text-anchor="middle" class="node-body">Log klik kontak ke agen</text>
    <text x="984" y="854" text-anchor="middle" class="node-body-sm" fill="#1d4ed8" font-weight="700">CRUD Terautentikasi</text>

    <!-- LAYER 1 NODES -->
    <rect x="1224" y="166" width="230" height="176" rx="10" fill="#ffffff" stroke="#0f766e" stroke-width="2.1" />
    <rect x="1235" y="177" width="208" height="38" rx="7" fill="#f0fdfa" />
    <rect x="1241" y="184" width="24" height="24" rx="6" fill="#ffffff" stroke="#99f6e4" />
    <use href="#brand-maplibre" x="1245" y="188" width="16" height="16" />
    <text x="1354" y="201" text-anchor="middle" class="node-title-sm" fill="#0f766e">Peta &amp; Area Insight</text>
    <text x="1339" y="236" text-anchor="middle" class="node-body">Grid heksagonal + pin listing</text>
    <text x="1339" y="258" text-anchor="middle" class="node-body">Skor 5 pilar &amp; risiko banjir</text>
    <text x="1339" y="280" text-anchor="middle" class="node-body">Median harga &amp; faskes sekitar</text>
    <text x="1339" y="302" text-anchor="middle" class="node-body">Komparasi &amp; ringkasan WA</text>
    <text x="1339" y="328" text-anchor="middle" class="node-body-sm" fill="#0f766e" font-weight="700">Peran: User (Pendatang)</text>

    <rect x="1224" y="422" width="230" height="176" rx="10" fill="#ffffff" stroke="#d97706" stroke-width="2.1" />
    <rect x="1235" y="433" width="208" height="38" rx="7" fill="#fef3c7" />
    <rect x="1241" y="440" width="24" height="24" rx="6" fill="#ffffff" stroke="#fde68a" />
    <use href="#brand-googlegemini" x="1245" y="444" width="16" height="16" />
    <text x="1354" y="457" text-anchor="middle" class="node-title-sm" fill="#92400e">Natural Language Query</text>
    <text x="1339" y="492" text-anchor="middle" class="node-body">Input prompt kebutuhan bebas</text>
    <text x="1339" y="514" text-anchor="middle" class="node-body">Tampil filter hasil parsing JSON</text>
    <text x="1339" y="536" text-anchor="middle" class="node-body">Penjelasan constraint relaxation</text>
    <text x="1339" y="558" text-anchor="middle" class="node-body">Top rekomendasi &amp; listing</text>
    <text x="1339" y="584" text-anchor="middle" class="node-body-sm" fill="#b45309" font-weight="700">Anchor-First UX</text>

    <rect x="1224" y="678" width="230" height="138" rx="10" fill="#ffffff" stroke="#1d4ed8" stroke-width="2.1" />
    <rect x="1235" y="689" width="208" height="36" rx="7" fill="#eff6ff" />
    <rect x="1241" y="695" width="24" height="24" rx="6" fill="#ffffff" stroke="#bfdbfe" />
    <use href="#brand-typescript" x="1245" y="699" width="16" height="16" />
    <text x="1354" y="712" text-anchor="middle" class="node-title-sm" fill="#1d4ed8">Dashboard Agen &amp; Admin</text>
    <text x="1339" y="746" text-anchor="middle" class="node-body">CRUD &amp; status listing (Agent)</text>
    <text x="1339" y="768" text-anchor="middle" class="node-body">Moderasi listing &amp; anchor (Admin)</text>
    <text x="1339" y="790" text-anchor="middle" class="node-body">Tautan kontak langsung agen</text>

    <!-- User Card + UI Stack strip -->
    <rect x="1224" y="842" width="230" height="72" rx="18" fill="#ccfbf1" stroke="#0f766e" stroke-width="2.1" />
    <use href="#ico-user" x="1238" y="857" width="42" height="42" />
    <text x="1290" y="871" class="pill-txt">Pengguna (3 Peran)</text>
    <text x="1290" y="889" class="node-body-sm" fill="#115e59">User • Agent • Admin</text>
    <rect x="1290" y="895" width="18" height="14" rx="3" fill="#0f172a" />
    <use href="#brand-react" x="1292" y="896" width="14" height="12" />
    <rect x="1312" y="895" width="18" height="14" rx="3" fill="#ffffff" />
    <use href="#brand-typescript" x="1314" y="896" width="14" height="12" />
    <rect x="1334" y="895" width="18" height="14" rx="3" fill="#ffffff" />
    <use href="#brand-tailwindcss" x="1336" y="896" width="14" height="12" />
    <rect x="1356" y="895" width="18" height="14" rx="3" fill="#ffffff" />
    <use href="#brand-maplibre" x="1358" y="896" width="14" height="12" />

    <!-- EDGE LABEL BADGES -->
    <rect x="336" y="458" width="92" height="36" rx="6" fill="#f0f9ff" stroke="#38bdf8" stroke-width="1.3" />
    <text x="382" y="473" text-anchor="middle" class="edge-lbl" fill="#0369a1">① Muat Tabel</text>
    <text x="382" y="487" text-anchor="middle" class="edge-lbl" fill="#0369a1">Analitik</text>

    <rect x="336" y="704" width="92" height="36" rx="6" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.3" />
    <text x="382" y="719" text-anchor="middle" class="edge-lbl" fill="#1d4ed8">② Seed Listing</text>
    <text x="382" y="733" text-anchor="middle" class="edge-lbl" fill="#1d4ed8">&amp; Anchor</text>

    <rect x="742" y="232" width="102" height="24" rx="6" fill="#f0fdfa" stroke="#5eead4" stroke-width="1.3" />
    <text x="793" y="248" text-anchor="middle" class="edge-lbl" fill="#0f766e">③ SQL read-only</text>

    <rect x="742" y="414" width="102" height="24" rx="6" fill="#ffffff" stroke="#5eead4" stroke-width="1.3" />
    <text x="793" y="430" text-anchor="middle" class="edge-lbl" fill="#0f766e">④ Query spasial</text>

    <rect x="745" y="616" width="96" height="24" rx="6" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.3" />
    <text x="793" y="632" text-anchor="middle" class="edge-lbl" fill="#1d4ed8">⑤ Filter listing</text>

    <rect x="749" y="748" width="88" height="24" rx="6" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.3" />
    <text x="793" y="764" text-anchor="middle" class="edge-lbl" fill="#1d4ed8">CRUD / JWT</text>

    <rect x="1122" y="380" width="80" height="36" rx="6" fill="#f1f5f9" stroke="#94a3b8" stroke-width="1.3" />
    <text x="1162" y="395" text-anchor="middle" class="edge-lbl" fill="#1e293b">⑥ HTTPS</text>
    <text x="1162" y="409" text-anchor="middle" class="edge-lbl" fill="#1e293b">/ JSON</text>

    <rect x="1122" y="624" width="80" height="36" rx="6" fill="#f1f5f9" stroke="#94a3b8" stroke-width="1.3" />
    <text x="1162" y="639" text-anchor="middle" class="edge-lbl" fill="#1e293b">⑥ HTTPS</text>
    <text x="1162" y="653" text-anchor="middle" class="edge-lbl" fill="#1e293b">/ JSON</text>

    <!-- Footer Legend -->
    <rect x="24" y="946" width="1452" height="32" rx="8" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2" />
    <text x="750" y="966" text-anchor="middle" class="footer-txt">
      Alur Data (Kiri → Kanan):   ① Muat tabel analitik (ETL/K-Means)   •   ② Seed dummy listing &amp; anchor   •   ③–④ Query spasial read-only   •   ⑤ Filter listing &amp; CRUD JWT   •   ⑥ Pertukaran HTTPS / JSON ke UI Multi-Role
    </text>
  </svg>
</main>
</html>
"""


def render_diagrams() -> None:
    import os

    local_browsers = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    exe = next((b for b in local_browsers if os.path.exists(b)), None)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=exe, headless=True) if exe else p.chromium.launch(headless=True)
        # Gambar 3.1 (820 x 1080 @ 3x DPR)
        page1 = browser.new_page(viewport={"width": 820, "height": 1080}, device_scale_factor=3)
        page1.goto(FIG_3_1_HTML.resolve().as_uri(), wait_until="load")
        page1.wait_for_timeout(200)
        page1.locator("#diagram").screenshot(path=str(FIG_3_1_PNG))
        page1.close()

        # Gambar 3.2 (1500 x 990 @ 3x DPR -> 4500 x 2970 landscape)
        page2 = browser.new_page(viewport={"width": 1500, "height": 990}, device_scale_factor=3)
        page2.goto(FIG_3_2_HTML.resolve().as_uri(), wait_until="load")
        page2.wait_for_timeout(200)
        page2.locator("#diagram").screenshot(path=str(FIG_3_2_LANDSCAPE_PNG))
        page2.close()
        browser.close()

    # Rotate Gambar 3.2 90° CCW for full-page portrait DOCX (2970 x 4500, matching LokaPas v3)
    with Image.open(FIG_3_2_LANDSCAPE_PNG) as im:
        rot = im.transpose(Image.Transpose.ROTATE_90)
        rot.save(FIG_3_2_ROTATED_PNG)
        print(f"Gambar 3.1 PNG: {FIG_3_1_PNG.stat().st_size} bytes")
        print(f"Gambar 3.2 Landscape PNG: {im.size} ({FIG_3_2_LANDSCAPE_PNG.stat().st_size} bytes)")
        print(f"Gambar 3.2 Rotated 90° PNG: {rot.size} ({FIG_3_2_ROTATED_PNG.stat().st_size} bytes)")


def main() -> None:
    symbols = fetch_brand_symbols()
    html = build_html(symbols)
    FIG_3_2_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote {FIG_3_2_HTML} ({len(html)} chars)")
    render_diagrams()


if __name__ == "__main__":
    main()
