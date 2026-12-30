#!/usr/bin/env python3
import re, pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
md = (REPO_ROOT / "docs" / "proposal" / "Proposal_TA_TerasSolo_V3424022.md").read_text(encoding="utf-8")
body_all = md[md.index("# RINGKASAN PROPOSAL"):md.index("# LAMPIRAN")]

print("=== BLACKLIST CHECK (Ringkasan -> Daftar Pustaka) ===")
blacklist = [
    r"kisi heksagon", r"ketergunaan", r"pohon keputusan", r"pascamasuk",
    r"cahaya malam", r"\bgalat\b", r"gerbang validasi", r"pengguna akhir",
    r"data terbuka", r"geospasial terbuka", r"\blapisan\b", r"proyeksi",
    r"antarwaktu", r"VPS Linux", r"Diagram Gantt", r"\*Sumber:",
    r"sumber terbuka", r"perangkat lunak terbuka", r"menjalankan tugas nyata",
    r"tanpa membaca kode internal", r"terpasang secara daring", r"teknologi utama",
    r"panduan wawancara", r"data geoportal yang lambat",
    r"area penyangga", r"segmen pelaku", r"terprakomputasi",
    r"keluaran model", r"pengujian otomatis", r"kemudahan penggunaan",
    r"\*night light\*", r"pembagian data acak", r"lingkungan uji lokal",
    r"pemuatan peta", r"koreksi manual", r"pemisahan ruang",
    r"uji fungsional", r"pengujian fungsional", r"titik aktivitas",
    r"tumpukan teknologi", r"\bkode sumber\b", r"\bantarmuka\b",
    r"\*DuckDB\*", r"\*PostgreSQL\*", r"\*FastAPI\*", r"\*React\*", r"\*Pydantic\*",
    r"\*Uber H3\*", r"di mana", r"\bdimana\b", r"(?:^|[.!?]\s+)Sedangkan\b",
    r"bukan sekadar", r"bukan berarti",
    # Added per academic & anti-raw-translate audit
    r"bahasa alami", r"pelonggaran", r"hasil eksak", r"umpan balik",
    r"\bturut\b", r"praktisi usaha", r"usaha kuliner",
    r"dijembatani", r"menjembatani",
]
fails = 0
for pat in blacklist:
    hits = re.findall(pat, body_all, re.I | re.M)
    if hits:
        print(f"  FAIL {pat}: {len(hits)}x -> {hits}")
        fails += 1
print(f"Blacklist failures: {fails}")

print("\n=== '29 Desember' LOCATION CHECK ===")
bab1 = md[md.index("# BAB I PENDAHULUAN"):md.index("# BAB II TINJAUAN PUSTAKA")]
bab2 = md[md.index("# BAB II TINJAUAN PUSTAKA"):md.index("# BAB III METODE PELAKSANAAN TUGAS AKHIR")]
bab3 = md[md.index("# BAB III METODE PELAKSANAAN TUGAS AKHIR"):md.index("# DAFTAR PUSTAKA")]
d_b1 = len(re.findall(r"29\s+Desember", bab1, re.I))
d_b2 = len(re.findall(r"29\s+Desember", bab2, re.I))
d_b3 = len(re.findall(r"29\s+Desember", bab3, re.I))
print(f"  BAB I: {d_b1} (must be 0) | BAB II: {d_b2} (access dates only) | BAB III: {d_b3} (must be 0)")
if d_b1 or d_b3:
    print("  FAIL: '29 Desember' leaked into BAB I or BAB III!")
    fails += 1

print("\n=== 'beserta' COUNT CHECK (target <= 20) ===")
beserta_cnt = len(re.findall(r"\bbeserta\b", body_all, re.I))
print(f"  beserta: {beserta_cnt}x (OK={beserta_cnt <= 20})")

print("\n=== ANTI-REPETITION CHECK ===")
full_body = md[md.index("# RINGKASAN PROPOSAL"):]
for label, pat, lim in [
    ("2.262 sel (only Bab 3.1)", r"2\.262", 1),
    ("Uber H3 Resolusi 9 (only 2.1.2)", r"Uber H3 Resolusi 9", 1),
    ("PostgreSQL 16 (only Tabel 3.2)", r"PostgreSQL 16", 1),
    ("100 hingga/sampai 150 (<= 2)", r"100\s+(?:hingga|sampai)\s+150", 2),
    ("30 hingga/sampai 50 (<= 2)", r"30\s+(?:hingga|sampai)\s+50", 2),
    ("15 hingga/sampai 20 (<= 2)", r"15\s+(?:hingga|sampai)\s+20", 2),
    ("10 hingga/sampai 20 (<= 2)", r"10\s+(?:hingga|sampai)\s+20", 2),
    ("open source (<= 11)", r"open\s+source", 11),
    ("SUS (<= 14)", r"\bSUS\b", 14),
    ("UAT (<= 7)", r"\bUAT\b", 7),
    ("Rumah123/Lamudi in Bab 1.1 (0)", r"Rumah123|Lamudi", None),
]:
    if "Bab 1.1" in label:
        seg = md[md.index("## 1.1"):md.index("## 1.2")]
        cnt = len(re.findall(pat, seg, re.I))
        print(f"  {label}: {cnt}x (OK={cnt==0})")
    else:
        cnt = len(re.findall(pat, full_body, re.I))
        print(f"  {label}: {cnt}x (OK={cnt<=lim})")

print("\n=== RINGKASAN CHECK ===")
m_ring = re.search(r"# RINGKASAN PROPOSAL\s+(.*?)\s+\*\*Kata kunci:\*\*\s*(.+)", md, re.S)
ring_text = m_ring.group(1).strip()
ring_paras = [p.strip() for p in re.split(r"\n\s*\n", ring_text) if p.strip()]
words = len(re.findall(r"\S+", ring_text))
cits = re.findall(r"\([A-Z][^)]*\d{4}[^)]*\)", ring_text)
kws = [k.strip() for k in m_ring.group(2).strip().splitlines()[0].split(";")]
kws_c = [re.sub(r"\*", "", k).lower() for k in kws]
print(f"  Paras: {len(ring_paras)}, Words: {words} (200-300), Citations: {cits}, Keywords: {len(kws)} alpha={kws_c==sorted(kws_c)} -> {kws_c}")

print("\n=== EM/EN DASH CHECK (prose) ===")
prose_no_bib = md[md.index("# RINGKASAN PROPOSAL"):md.index("# DAFTAR PUSTAKA")]
em_hits = prose_no_bib.count("\u2014")
en_hits = prose_no_bib.count("\u2013")
print(f"  em-dash={em_hits}, en-dash={en_hits}")

print("\n=== EQUATIONS & CITATIONS ===")
print("  Equations:", len([ln for ln in md.splitlines() if ln.strip().startswith("$$")]))
body_c = md[md.index("# BAB I PENDAHULUAN"):md.index("# DAFTAR PUSTAKA")]
bib = md[md.index("# DAFTAR PUSTAKA"):md.index("# LAMPIRAN")]
bib_entries = [p.strip() for p in re.split(r"\n\s*\n", bib) if p.strip() and not p.strip().startswith("#") and p.strip() != "---"]
missing = []
for e in bib_entries:
    key = e.split("(")[0].strip()
    yr = re.search(r"\((\d{4}[a-z]?)\)", e).group(1)
    first = key.split(",")[0].strip()
    for org in ["Badan Pusat Statistik", "Earth Observation Group", "Pemerintah Kota Surakarta", "OpenStreetMap", "Overture Maps", "Foursquare", "WorldPop"]:
        if org in first:
            first = org
    if not (first in body_c and yr in body_c):
        missing.append((first, yr))
print(f"  BIB SYNC: {len(bib_entries)-len(missing)}/{len(bib_entries)} | missing={missing}")
bad_3auth = re.findall(r"Bangor,\s*Kortum|Tong,\s*Ben|Miladan,\s*Ariani|Noviani,\s*Marfuah|Vitianingsih,\s*Ullum|Li,\s*Zhao", body_c)
print(f"  3-author full citations left in body: {len(bad_3auth)} -> {bad_3auth}")
