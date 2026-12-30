#!/usr/bin/env python3
"""Build 12-slide widescreen (16:9) Sempro presentation deck for TerasSolo."""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

REPO_ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = REPO_ROOT / "docs" / "proposal" / "figures"

OUT_PPTX = REPO_ROOT / "Presentasi_Sempro_TerasSolo_V3424022.pptx"
LOGO_UNS = FIG_DIR / "logo_uns.png"
FIG_3_1 = FIG_DIR / "terassolo_3_1_metode_pengembangan.png"
FIG_3_2 = FIG_DIR / "terassolo_3_2_arsitektur_sistem_landscape.png"
FIG_3_3 = FIG_DIR / "terassolo_3_3_jadwal_kerja.png"

# TerasSolo palette (DESIGN.md compliant: no purple/cyan gradients, no neon glow)
WARM_STONE = RGBColor(0xFA, 0xFA, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
TEAL_DARK = RGBColor(0x11, 0x5E, 0x59)
TEAL_SOFT = RGBColor(0xF0, 0xFD, 0xFA)
TEAL_BORDER = RGBColor(0x99, 0xF6, 0xE4)
SLATE = RGBColor(0x0F, 0x17, 0x2A)
SLATE_MID = RGBColor(0x33, 0x41, 0x55)
SLATE_MUTED = RGBColor(0x64, 0x74, 0x8B)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)
AMBER = RGBColor(0xD9, 0x77, 0x06)
AMBER_SOFT = RGBColor(0xFF, 0xFB, 0xEB)
AMBER_BORDER = RGBColor(0xFC, 0xD3, 0x4D)
AMBER_DARK = RGBColor(0x92, 0x40, 0x0E)
ROSE = RGBColor(0xE1, 0x1D, 0x48)
ROSE_SOFT = RGBColor(0xFF, 0xF1, 0xF2)
EMERALD = RGBColor(0x05, 0x96, 0x69)

FONT = "Segoe UI"
TOTAL_SLIDES = 12


def set_bg(slide, color=WARM_STONE):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color, border_color=None, border_pt=1.0, rounded=False):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(st, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    if rounded and hasattr(shp, "adjustments") and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.06
    return shp


def add_text(slide, left, top, width, height, text, size=14, bold=False, italic=False, color=SLATE,
             align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.18):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_bullets(slide, left, top, width, height, items, size=12.5, color=SLATE_MID, space_after=6, line_spacing=1.22):
    """items: list of (bold_prefix_or_None, text)"""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, (prefix, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        rb = p.add_run()
        rb.text = "•  "
        rb.font.name = FONT
        rb.font.size = Pt(size)
        rb.font.bold = True
        rb.font.color.rgb = TEAL
        if prefix:
            rp = p.add_run()
            rp.text = prefix + " "
            rp.font.name = FONT
            rp.font.size = Pt(size)
            rp.font.bold = True
            rp.font.color.rgb = SLATE
        rt = p.add_run()
        rt.text = body
        rt.font.name = FONT
        rt.font.size = Pt(size)
        rt.font.color.rgb = color
    return tb


def add_header(slide, eyebrow, title, slide_num):
    set_bg(slide, WARM_STONE)
    # Thin top accent bar
    add_rect(slide, 0, 0, 13.333, 0.08, TEAL)
    # Eyebrow pill
    pill = add_rect(slide, 0.55, 0.28, 3.0, 0.28, TEAL_SOFT, TEAL_BORDER, 0.8, rounded=True)
    p = pill.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    pill.text_frame.margin_left = Inches(0.12)
    r = p.add_run()
    r.text = eyebrow.upper()
    r.font.name = FONT
    r.font.size = Pt(9.0)
    r.font.bold = True
    r.font.color.rgb = TEAL_DARK
    # Title
    add_text(slide, 0.55, 0.60, 12.2, 0.56, title, size=24, bold=True, color=SLATE, line_spacing=1.08)
    # Divider line
    add_rect(slide, 0.55, 1.22, 12.23, 0.018, BORDER)
    # Footer
    add_rect(slide, 0.55, 7.05, 12.23, 0.012, BORDER)
    add_text(slide, 0.55, 7.11, 9.5, 0.28,
             "TerasSolo  |  Seminar Proposal Tugas Akhir  |  Dicky Candra Permana (V3424022)  |  D3 TI SV UNS",
             size=8.8, color=SLATE_MUTED)
    add_text(slide, 11.4, 7.11, 1.38, 0.28, f"{slide_num} / {TOTAL_SLIDES}",
             size=9.2, bold=True, color=TEAL_DARK, align=PP_ALIGN.RIGHT)


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def add_table_styled(slide, left, top, width, height, rows, col_widths, font_size=10.5, header_bg=TEAL):
    n_rows, n_cols = len(rows), len(rows[0])
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.05)
            cell.margin_bottom = Inches(0.05)
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = header_bg
            elif ri == n_rows - 1 and "TerasSolo" in str(row[0]):
                cell.fill.fore_color.rgb = TEAL_SOFT
            elif ri % 2 == 0:
                cell.fill.fore_color.rgb = ROW_ALT
            else:
                cell.fill.fore_color.rgb = WHITE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.line_spacing = 1.12
            p.alignment = PP_ALIGN.CENTER if (ci == 0 and n_cols >= 4 and len(str(val)) <= 4) else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT
            r.font.size = Pt(font_size if ri > 0 else font_size)
            r.font.bold = (ri == 0) or (ci == 0 and ri > 0 and "TerasSolo" in str(val))
            r.font.color.rgb = WHITE if ri == 0 else (TEAL_DARK if (ri == n_rows - 1 and "TerasSolo" in str(row[0])) else SLATE)
    return shape


def fit_picture(slide, img_path, box_left, box_top, box_w, box_h):
    from PIL import Image
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = box_w / box_h
    if ratio > box_ratio:
        w = box_w
        h = box_w / ratio
    else:
        h = box_h
        w = box_h * ratio
    left = box_left + (box_w - w) / 2
    top = box_top + (box_h - h) / 2
    return slide.shapes.add_picture(str(img_path), Inches(left), Inches(top), width=Inches(w), height=Inches(h))


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1 — SAMPUL
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, SLATE)
    # Right decorative architectural panel (teal solid block, no gradient/neon)
    add_rect(s1, 9.75, 0, 3.583, 7.5, TEAL)
    add_rect(s1, 9.75, 0, 0.12, 7.5, AMBER)
    # UNS Logo inside clean white rounded frame on right panel
    add_rect(s1, 10.55, 1.55, 2.0, 2.0, WHITE, rounded=True)
    s1.shapes.add_picture(str(LOGO_UNS), Inches(10.75), Inches(1.75), width=Inches(1.6))
    add_text(s1, 10.05, 3.85, 3.0, 0.9,
             "UNIVERSITAS SEBELAS MARET\nSekolah Vokasi\nD3 Teknik Informatika",
             size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER, line_spacing=1.3)
    add_text(s1, 10.05, 5.15, 3.0, 1.0,
             "PROTOTIPE AKTIF\nterassolo.thearinazs.my.id\n\nSolo Raya • 2.262 Sel H3",
             size=10.5, color=TEAL_SOFT, align=PP_ALIGN.CENTER, line_spacing=1.3)

    # Left title content
    tag = add_rect(s1, 0.75, 0.95, 3.5, 0.36, TEAL_DARK, rounded=True)
    p = tag.text_frame.paragraphs[0]
    tag.text_frame.margin_left = Inches(0.14)
    r = p.add_run()
    r.text = "SEMINAR PROPOSAL TUGAS AKHIR  •  2026"
    r.font.name = FONT
    r.font.size = Pt(9.5)
    r.font.bold = True
    r.font.color.rgb = TEAL_SOFT

    add_text(s1, 0.75, 1.55, 8.6, 2.55,
             "Rancang Bangun TerasSolo:\nSistem Rekomendasi Hunian dan Intelijen Kawasan Berbasis Natural Language Query, Data Geospasial Open Source, dan Arsitektur Multi-Role di Wilayah Solo Raya",
             size=28, bold=True, color=WHITE, line_spacing=1.18)

    add_rect(s1, 0.75, 4.45, 2.2, 0.06, AMBER)

    add_text(s1, 0.75, 4.78, 8.4, 1.35,
             "Penyaji:  Dicky Candra Permana  (NIM V3424022)\n"
             "Pembimbing:  Eko Harry Pratisto, S.T., M.Info.Tech., Ph.D.  (NIP. 1981112420130201)\n"
             "Program Studi Diploma Tiga Teknik Informatika  •  Surakarta, Desember 2026",
             size=13, color=RGBColor(0xE2, 0xE8, 0xF0), line_spacing=1.55)
    add_notes(s1, "Salam pembuka, perkenalan nama & NIM, paparkan judul resmi TerasSolo secara ringkas (±40 detik).")

    # =========================================================================
    # SLIDE 2 — LATAR BELAKANG & REALITAS SPASIAL SOLO RAYA
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "01 • Latar Belakang", "Pendatang Baru Tanpa Peta Mental di Wilayah Solo Raya", 2)

    # Top KPI strip (4 cards)
    kpis = [
        ("46,51 km²", "Luas Kota Surakarta", "BPS Surakarta (2026)"),
        ("529.966 jiwa", "Penduduk Surakarta", "Kepadatan 11.343 jiwa/km²"),
        ("29,47%", "Usia Muda 15–34 th", "156.200 jiwa (BPS, 2026)"),
        ("2.262 sel H3", "Aglomerasi Solo Raya", "469 kota + 1.793 penyangga"),
    ]
    for i, (num, lbl, sub) in enumerate(kpis):
        x = 0.55 + i * 3.12
        add_rect(s2, x, 1.48, 2.88, 1.25, WHITE, BORDER, 1.0, rounded=True)
        add_text(s2, x + 0.14, 1.62, 2.6, 0.45, num, size=22, bold=True, color=TEAL)
        add_text(s2, x + 0.14, 2.09, 2.6, 0.28, lbl, size=11.5, bold=True, color=SLATE)
        add_text(s2, x + 0.14, 2.36, 2.6, 0.25, sub, size=9.8, color=SLATE_MUTED)

    # Bottom 2 cards
    add_rect(s2, 0.55, 3.00, 6.0, 3.72, WHITE, BORDER, 1.0, rounded=True)
    add_text(s2, 0.80, 3.22, 5.5, 0.36, "Perilaku Pencarian & Ekspansi Wilayah", size=15, bold=True, color=TEAL_DARK)
    add_bullets(s2, 0.80, 3.68, 5.5, 2.8, [
        ("Zero Awareness Space:", "Pendatang memulai pencarian dari 1–2 titik tujuan harian (kantor/kampus), bukan nama kecamatan (Brown & Moore, 1970)."),
        ("Batas Kota Sempit:", "Hunian meluas ke koridor penyangga Colomadu, Solo Baru, Kartasura, dan Ngemplak (Noviani et al., 2024)."),
        ("Celah Layanan Lokal:", "Belum tersedia platform Solo Raya yang memadukan konteks lingkungan, anchor-first, dan natural language query."),
    ], size=12.5, space_after=11)

    add_rect(s2, 6.78, 3.00, 6.0, 3.72, AMBER_SOFT, AMBER_BORDER, 1.0, rounded=True)
    add_text(s2, 7.03, 3.22, 5.5, 0.36, "Tiga Risiko Lokal yang Sering Terlewat", size=15, bold=True, color=AMBER_DARK)
    add_bullets(s2, 7.03, 3.68, 5.5, 2.8, [
        ("Banjir Cekungan Bengawan Solo:", "Kerawanan genangan berbeda tajam antarkelurahan di dekat Bengawan Solo dan anak sungainya (Miladan et al., 2019)."),
        ("Perlintasan KA & Gerbang Komuter:", "Antrean rutin di Pasar Nongko, S. Parman, Tugu Kartasura, Jembatan Bacem, dan Flyover Palur memengaruhi waktu tempuh."),
        ("Lebar Jalan & Klaim Subjektif:", "Foto interior iklan jarang memperlihatkan akses masuk mobil maupun kebisingan lingkungan sekitar."),
    ], size=12.5, space_after=11)
    add_notes(s2, "Tekankan kontras luas Kota Surakarta (46,51 km²) vs ekspansi Solo Raya dan 3 risiko lokal yang sering terlewat (±1 menit).")

    # =========================================================================
    # SLIDE 3 — CELAH PORTAL PROPERTI VS SOLUSI TERASSOLO
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "02 • Masalah & Solusi", "Celah Portal Properti Publik vs Pendekatan TerasSolo", 3)

    cards = [
        ("PORTAL PROPERTI INDONESIA", "Rumah123 & Lamudi", ROSE_SOFT, RGBColor(0xFE, 0xCA, 0xCA), ROSE, [
            ("Kuat di:", "Katalog fisik, foto properti, luas, dan kontak agen."),
            ("Kelemahan:", "Memaksa filter nama kecamatan sejak awal."),
            ("Celah lokasi:", "Tanpa skor kecocokan titik tujuan, peringatan banjir, atau perlintasan KA."),
        ]),
        ("PORTAL LUAR NEGERI", "Domain.com.au (Australia)", WHITE, BORDER, AMBER_DARK, [
            ("Kuat di:", "Peta + school catchment & ringkasan harga median."),
            ("Kelemahan:", "Khusus pasar Australia; tetap butuh hafal nama sub-wilayah."),
            ("Celah UX:", "Belum menerima prompt bebas pendatang."),
        ]),
        ("RANCANGAN TA", "TerasSolo (Solo Raya)", TEAL_SOFT, TEAL_BORDER, TEAL_DARK, [
            ("Pencarian LLM:", "Teks bebas → JSON terstruktur Pydantic, 0% halusinasi."),
            ("Area Insight:", "Skor 5 pilar aditif, K-Means, risiko banjir, median harga."),
            ("Multi-Role:", "Dummy listing siap dikelola user, agent, dan admin."),
        ]),
    ]
    for i, (badge, title, bg, bd, tc, pts) in enumerate(cards):
        x = 0.55 + i * 4.18
        add_rect(s3, x, 1.55, 3.88, 4.10, bg, bd, 1.4, rounded=True)
        add_text(s3, x + 0.24, 1.80, 3.4, 0.26, badge, size=9.5, bold=True, color=tc)
        add_text(s3, x + 0.24, 2.08, 3.4, 0.42, title, size=17, bold=True, color=SLATE)
        add_rect(s3, x + 0.24, 2.58, 3.4, 0.02, bd)
        add_bullets(s3, x + 0.24, 2.78, 3.4, 2.6, pts, size=12.2, space_after=12)

    # Bottom takeaway strip
    add_rect(s3, 0.55, 5.95, 12.23, 0.80, SLATE, rounded=True)
    add_text(s3, 0.82, 6.08, 11.7, 0.54,
             "Tesis Solusi:  Pendatang cukup mengetik kebutuhan dalam bahasa sehari-hari (contoh: \"Tanah min. 300 m² dekat SMA 1\"), lalu TerasSolo menyaring zona & listing secara deterministik disertai penjelasan alasan yang transparan.",
             size=12.5, bold=True, color=WHITE, valign=MSO_ANCHOR.MIDDLE)
    add_notes(s3, "Bandingkan portal lokal (observasi 29 Des 2026), inspirasi Domain.com.au dari diskusi Pak Aji, dan posisi TerasSolo (±55 detik).")

    # =========================================================================
    # SLIDE 4 — RUMUSAN MASALAH, TUJUAN & RUANG LINGKUP
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "03 • Fokus Penelitian", "Rumusan Masalah, Tujuan, dan Batasan Ruang Lingkup", 4)

    add_rect(s4, 0.55, 1.50, 6.0, 5.20, WHITE, BORDER, 1.0, rounded=True)
    add_text(s4, 0.80, 1.72, 5.5, 0.36, "Rumusan Masalah & Tujuan (Selaras 1-ke-1)", size=14.5, bold=True, color=TEAL_DARK)
    add_bullets(s4, 0.80, 2.20, 5.5, 4.2, [
        ("RM 1 → Pemetaan Data:", "Memetakan kebutuhan pencarian hunian pendatang baru Solo Raya memakai data geospasial open source dan anchor terkurasi."),
        ("RM 2 → Rancang Bangun:", "Membangun aplikasi web TerasSolo yang memadukan natural language query LLM, intelijen kawasan (skor aditif + K-Means), dan manajemen dummy listing multi-role."),
        ("RM 3 → Evaluasi Terpadu:", "Menguji fungsional & performa (< 100 ms peta; < 3 dtk LLM), akurasi parsing LLM (≥ 85%; 0% halusinasi), verifikasi lapangan, serta skor SUS (≥ 68)."),
    ], size=12.8, space_after=16, line_spacing=1.28)

    add_rect(s4, 6.78, 1.50, 6.0, 5.20, TEAL_SOFT, TEAL_BORDER, 1.0, rounded=True)
    add_text(s4, 7.03, 1.72, 5.5, 0.36, "Ruang Lingkup & Batasan Tegas (Subbab 1.5)", size=14.5, bold=True, color=TEAL_DARK)
    add_bullets(s4, 7.03, 2.20, 5.5, 4.2, [
        ("Wilayah & Asimetri Data:", "Aglomerasi Solo Raya; RDTR, halte BST, dan Perwali NSR penuh di Kota Surakarta, sedangkan penyangga memakai proksi data terbuka seragam."),
        ("Dummy Listing & Multi-Role:", "100–150 dummy listing tanpa scraping pihak ketiga pada 3 peran (user, agent, admin); tanpa transaksi, sewa daring, maupun payment gateway."),
        ("Peran Terbatas LLM:", "LLM hanya menghasilkan JSON parameter tervalidasi Pydantic, bukan daftar properti bebas, agar 0% halusinasi."),
        ("Di Luar Cakupan (Next Step):", "Monetisasi freemium/pay-per-access dan laporan mikro komunitas (mati lampu, toa ibadah, bakar sampah/jerami)."),
    ], size=12.3, space_after=12, line_spacing=1.24)
    add_notes(s4, "Jelaskan keselarasan RM 1–3 dengan Tujuan 1–3 serta batas scope agar sidang Juni 2027 tetap realistis (±55 detik).")

    # =========================================================================
    # SLIDE 5 — TINJAUAN PUSTAKA & POSISI TA
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "04 • Tinjauan Pustaka", "Perbandingan Penelitian & Platform Terdahulu", 5)

    tbl_rows = [
        ["Referensi / Platform", "Fokus Utama", "Kelebihan Utama", "Keterbatasan"],
        ["Vitianingsih et al. (2024)", "WebGIS kesesuaian hunian (MCDA)", "Pembobotan multi-kriteria terukur", "Statis; tanpa LLM query & listing"],
        ["Jiang & Yang (2024); Mansourian & Oucheikh (2024)", "NL ke SQL / analisis GIS via LLM", "Akses analisis spasial lebih mudah", "Umum; bukan alur hunian multi-role"],
        ["Li et al. (2024)", "Structured output geospasial LLM", "JSON spasial lebih konsisten", "Tanpa constraint relaxation hunian"],
        ["Domain.com.au (obs. 29 Des 2026)", "Portal properti berbasis peta", "School catchment & median harga", "Khusus Australia; tanpa prompt bebas"],
        ["Rumah123 / Lamudi (obs. 29 Des 2026)", "Iklan jual-sewa properti Indonesia", "Katalog fisik & kontak agen lengkap", "Filter kecamatan; tanpa skor risiko"],
        ["TerasSolo (Rancangan TA)", "WebGIS hunian, LLM & multi-role", "Anchor-first, K-Means, LLM deterministik", "Satu aglomerasi; dummy listing"],
    ]
    add_table_styled(s5, 0.55, 1.50, 12.23, 4.15, tbl_rows, [3.15, 2.90, 3.05, 3.13], font_size=10.8)

    add_rect(s5, 0.55, 5.90, 12.23, 0.85, WHITE, TEAL, 1.2, rounded=True)
    add_text(s5, 0.82, 6.02, 11.7, 0.62,
             "Posisi Tugas Akhir (Diploma Tiga Vokasi):  Tidak mengklaim penemuan algoritma dasar baru. Kontribusi utama terletak pada integrasi rekayasa perangkat lunak terapan yang menggabungkan orientasi anchor-first, GIS-MCDA + K-Means, pencarian LLM tervalidasi Pydantic, dan arsitektur multi-role pada data lokal Solo Raya.",
             size=11.8, color=SLATE, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.22)
    add_notes(s5, "Pisahkan studi akademik dari observasi langsung platform komersial; tegaskan posisi D3 vokasi tanpa klaim novelty algoritma baru (±50 detik).")

    # =========================================================================
    # SLIDE 6 — CAKUPAN SOLO RAYA & FUSI DATA GEOSPASIAL
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "05 • Data & Wilayah", "Cakupan Solo Raya (2.262 Sel H3) & Fusi 25.333 POI", 6)

    # Left: data sources table
    data_rows = [
        ["Sumber Data", "Volume / Cakupan", "Peran"],
        ["Overture Maps (2026-11-18.0)", "22.743 places • 65.666 jalan • 406.764 bangunan", "Basis POI, jalan, tapak"],
        ["Foursquare OS (2026-11-17)", "13.128 POI aktif", "Pengaya fasilitas"],
        ["OpenStreetMap Overpass", "1.874 POI • 2.441 titik sungai", "POI & jarak sungai"],
        ["WFS Surakarta & BPBD", "8.938 RDTR (5.016 permukiman) • 675 BST", "Zonasi, BST, banjir"],
        ["Perwali No. 24 Tahun 2024", "Zona A–D ruas jalan Surakarta", "Indikasi biaya NSR"],
        ["WorldPop & VIIRS 2025", "Usia penduduk 100 m • nighttime lights", "Profil & keramaian"],
        ["Kurasi Anchor & Listing", "30+ anchor • 100–150 dummy listing", "Bebas noise geocoding"],
    ]
    add_table_styled(s6, 0.55, 1.50, 7.85, 5.15, data_rows, [2.75, 3.05, 2.05], font_size=10.3)

    # Right: region breakdown cards
    add_rect(s6, 8.65, 1.50, 4.13, 2.75, TEAL_SOFT, TEAL_BORDER, 1.2, rounded=True)
    add_text(s6, 8.90, 1.70, 3.65, 0.34, "Distribusi 2.262 Sel H3 Res-9", size=13.5, bold=True, color=TEAL_DARK)
    add_bullets(s6, 8.90, 2.12, 3.65, 1.95, [
        ("Kota Surakarta:", "469 sel (46,51 km²)"),
        ("Kab. Sukoharjo:", "1.059 sel (Solo Baru, UMS, Kartasura)"),
        ("Kab. Karanganyar:", "506 sel (Colomadu, Palur)"),
        ("Kab. Boyolali:", "228 sel (Ngemplak & Bandara)"),
    ], size=11.5, space_after=8)

    add_rect(s6, 8.65, 4.48, 4.13, 2.17, AMBER_SOFT, AMBER_BORDER, 1.2, rounded=True)
    add_text(s6, 8.90, 4.68, 3.65, 0.34, "Konteks Risiko & Fasilitas", size=13.5, bold=True, color=AMBER_DARK)
    add_bullets(s6, 8.90, 5.08, 3.65, 1.4, [
        ("Status banjir:", "1.429 rendah • 462 sedang • 371 tinggi"),
        ("Bottleneck:", "7 perlintasan KA & simpul komuter"),
        ("Deduplikasi:", "25.333 POI lintas 8 kelompok"),
    ], size=11.3, space_after=8)
    add_notes(s6, "Sampaikan seluruh angka nyata dari terassolo.duckdb dan tekankan mengapa kurasi anchor diperlukan untuk mengatasi geocoding noise (±55 detik).")

    # =========================================================================
    # SLIDE 7 — METODE PENGEMBANGAN AGILE ITERATIF (EMBED GAMBAR 3.1)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "06 • Metode Pengembangan", "Metode Agile Iteratif Berorientasi Pengguna", 7)

    add_rect(s7, 0.55, 1.42, 4.85, 5.38, WHITE, BORDER, 1.0, rounded=True)
    fit_picture(s7, FIG_3_1, 0.65, 1.50, 4.65, 5.22)

    add_rect(s7, 5.65, 1.42, 7.13, 5.38, WHITE, BORDER, 1.0, rounded=True)
    add_text(s7, 5.95, 1.65, 6.5, 0.38, "Ringkasan 5 Fase & 3 Sprint (Gambar 3.1)", size=15.5, bold=True, color=TEAL_DARK)
    add_bullets(s7, 5.95, 2.18, 6.5, 4.3, [
        ("Fase 1 — User Discovery:", "Observasi portal eksisting & wawancara pendatang/agen (pola anchor-first & Area Insight) menjadi backlog prioritas."),
        ("Fase 2 — Perancangan & Kurasi:", "Skema multi-role, JSON schema LLM, desain UI Area Insight, dan kurasi titik anchor bebas geocoding noise."),
        ("Sprint 1 — Data & K-Means:", "Finalisasi 2.262 sel H3 Solo Raya, skor aditif 5 pilar, dan klasterisasi K-Means (k = 5)."),
        ("Sprint 2 — LLM Query & Auth API:", "LLM-to-Spatial JSON (Pydantic), fallback parser deterministik, constraint relaxation, serta JWT 3 peran."),
        ("Sprint 3 — UI Area Insight & Listing:", "Pin dummy listing di peta, median harga sekitar, dashboard agen, dan panel moderasi admin."),
        ("Fase 4–5 — Uji & Pelaporan:", "Black-box, grey-box, performa, evaluasi prompt LLM, survei anchor, UAT/SUS, Turnitin, dan Ujian TA."),
    ], size=12.0, space_after=11, line_spacing=1.22)
    add_notes(s7, "Rujuk Gambar 3.1 di kiri dan jelaskan fokus tiap Sprint sehingga progres cepat terukur menuju Juni 2027 (±45 detik).")

    # =========================================================================
    # SLIDE 8 — ARSITEKTUR 4-LAYER & TECH STACK (EMBED GAMBAR 3.2)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "07 • Arsitektur Sistem", "Arsitektur 4-Layer & Pemisahan Dual-Database", 8)

    add_rect(s8, 0.55, 1.38, 12.23, 5.45, WHITE, BORDER, 1.0, rounded=True)
    fit_picture(s8, FIG_3_2, 0.68, 1.46, 11.97, 5.29)
    add_notes(s8, "Jelaskan alur kiri-ke-kanan: Layer 4 ETL/K-Means → Layer 3 Dual-DB (DuckDB Spatial read-only vs PostgreSQL 16 Alembic) → Layer 2 FastAPI (Spasial, LLM Query Parser + Fallback, Auth/Listing) → Layer 1 React/MapLibre/Deck.gl (±55 detik).")

    # =========================================================================
    # SLIDE 9 — MEKANISME INTI (4 PILAR)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "08 • Mekanisme Inti", "Skor Aditif, K-Means, LLM Query Deterministik, & Multi-Role", 9)

    quads = [
        (0.55, 1.48, "1. Skor Hunian Aditif (0–100)", TEAL, TEAL_SOFT, [
            ("5 pilar berbobot:", "Commute, tranquility, amenity, flood safety, dan affordability."),
            ("Transparan:", "50 + Σkontribusi = skor untuk 3 profil (Keluarga, Pekerja, Perantau)."),
            ("Multi-anchor:", "Hingga 4 titik tujuan & saran alternatif nyaman (< 1,5 km)."),
        ]),
        (6.78, 1.48, "2. Karakter Kawasan (K-Means, k = 5)", SLATE, WHITE, [
            ("5 arketipe Solo Raya:", "Pusat Kota, Koridor Kampus, Permukiman Inti, Suburban Lega, Pinggiran Hemat."),
            ("Baseline purwarupa:", "Silhouette 0,1810  |  Davies-Bouldin 1,6762."),
            ("Fungsi UX:", "Memberi label lingkungan instan bagi pendatang baru."),
        ]),
        (0.55, 4.22, "3. LLM-to-Spatial Query & Relaxation", AMBER_DARK, AMBER_SOFT, [
            ("Alur aman:", "Teks bebas → LLM JSON → Validasi Pydantic → SQL deterministik."),
            ("Fallback & bebas halusinasi:", "Rule parser aktif jika API timeout; 0% listing fiktif."),
            ("Constraint relaxation:", "Jika exact match 0, filter luas/radius/harga dilonggarkan bertahap secara transparan."),
        ]),
        (6.78, 4.22, "4. Dummy Listing & Multi-Role JWT", TEAL_DARK, WHITE, [
            ("User (Pendatang):", "Cari properti, cek Area Insight & median harga, simpan/bandingkan, klik kontak."),
            ("Agent (Mitra Agen):", "CRUD listing mandiri, ubah status tersedia/terjual/tersewa, lihat klik minat."),
            ("Admin:", "Moderasi listing (approved/rejected) & kurasi anchor landmarks."),
        ]),
    ]
    for x, y, title, hc, bg, pts in quads:
        add_rect(s9, x, y, 6.0, 2.52, bg, BORDER, 1.0, rounded=True)
        add_rect(s9, x, y, 6.0, 0.44, hc, rounded=False)
        add_text(s9, x + 0.20, y + 0.08, 5.6, 0.30, title, size=13.5, bold=True, color=WHITE)
        add_bullets(s9, x + 0.20, y + 0.60, 5.6, 1.80, pts, size=11.7, space_after=8, line_spacing=1.18)
    add_notes(s9, "Uraikan keempat mekanisme inti secara lugas; berikan contoh prompt 'tanah min. 300 m² dekat SMA 1' untuk memperlihatkan constraint relaxation (±1 menit 5 detik).")

    # =========================================================================
    # SLIDE 10 — RANCANGAN EVALUASI, INDIKATOR & LUARAN
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "09 • Evaluasi & Luaran", "Indikator Keberhasilan Terukur & Luaran Tugas Akhir", 10)

    eval_rows = [
        ["Fokus Pengujian", "Metrik", "Target Keberhasilan"],
        ["Black-Box (3 peran)", "Kesesuaian skenario utama", "100% lulus tanpa critical error"],
        ["Grey-Box & Otomatis", "JWT multi-role, Pydantic, skor aditif", "100% pytest/Vitest CI lulus"],
        ["Performa Aplikasi", "Latensi peta, inspect, & LLM", "< 100 ms peta; < 3 dtk LLM lokal"],
        ["LLM Query & Lapangan", "Intent/slot acc., halusinasi, audit", "≥ 85% (30–50 prompt), 0% halusinasi, 15–20 titik"],
        ["Usability Testing", "Skor rata-rata SUS (10–20 resp.)", "SUS ≥ 68 (kategori acceptable)"],
    ]
    add_table_styled(s10, 0.55, 1.48, 8.0, 3.85, eval_rows, [2.45, 2.65, 2.90], font_size=10.8)

    # Equation card
    add_rect(s10, 0.55, 5.55, 8.0, 1.18, TEAL_SOFT, TEAL_BORDER, 1.0, rounded=True)
    add_text(s10, 0.80, 5.68, 7.5, 0.30, "Persamaan (3.1) — Perhitungan System Usability Scale (Brooke, 1996)",
             size=11, bold=True, color=TEAL_DARK)
    add_text(s10, 0.80, 6.02, 7.5, 0.56,
             "SUS = 2,5 × [ Σ (r_m − 1) untuk m ganjil + Σ (5 − r_m) untuk m genap ]\n(ambang batas ≥ 68, kategori acceptable — Bangor et al., 2008)",
             size=11.5, bold=True, color=SLATE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.28)

    # Right column: 4 Luaran
    add_rect(s10, 8.78, 1.48, 4.0, 5.25, WHITE, BORDER, 1.0, rounded=True)
    add_text(s10, 9.03, 1.72, 3.5, 0.38, "4 Luaran Tugas Akhir", size=15, bold=True, color=TEAL_DARK)
    outputs = [
        ("1. Aplikasi Web TerasSolo:", "Multi-role (user, agent, admin) terdeploy & siap pakai."),
        ("2. Basis Data & Dummy Listing:", "2.262 sel H3 Solo Raya, anchor terkurasi, 100–150 listing."),
        ("3. Laporan Hasil Uji Sistem:", "Rekap black/grey-box, latensi, akurasi LLM, lapangan, & SUS."),
        ("4. Laporan TA & Panduan:", "Naskah sesuai standar SV UNS beserta petunjuk tiap peran."),
    ]
    add_bullets(s10, 9.03, 2.25, 3.5, 4.1, outputs, size=12.0, space_after=15, line_spacing=1.24)
    add_notes(s10, "Soroti target terukur (terutama 0% halusinasi LLM, < 100 ms peta, SUS ≥ 68) dan 4 luaran konkret TA (±50 detik).")

    # =========================================================================
    # SLIDE 11 — JADWAL KERJA, ETIK & DEKLARASI AI
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "10 • Jadwal & Etika", "Rencana Kerja Januari–Juni 2027, Etika, & Deklarasi AI", 11)

    add_rect(s11, 0.55, 1.40, 12.23, 4.28, WHITE, BORDER, 1.0, rounded=True)
    fit_picture(s11, FIG_3_3, 0.70, 1.48, 11.93, 4.12)

    # Bottom compliance strip
    add_rect(s11, 0.55, 5.84, 3.92, 0.96, TEAL_SOFT, TEAL_BORDER, 1.0, rounded=True)
    add_text(s11, 0.72, 5.95, 3.58, 0.76,
             "UU No. 27/2022 (PDP)\nInformed consent, anonimisasi responden, & dummy listing tanpa kontak pihak ketiga.",
             size=10.3, color=SLATE, line_spacing=1.25)

    add_rect(s11, 4.71, 5.84, 3.92, 0.96, AMBER_SOFT, AMBER_BORDER, 1.0, rounded=True)
    add_text(s11, 4.88, 5.95, 3.58, 0.76,
             "Perrek UNS No. 21/2026 (AI)\nLLM dibatasi sebagai query parser; AI penulisan hanya proofreading & asistensi kode.",
             size=10.3, color=SLATE, line_spacing=1.25)

    add_rect(s11, 8.87, 5.84, 3.91, 0.96, WHITE, BORDER, 1.0, rounded=True)
    add_text(s11, 9.04, 5.95, 3.58, 0.76,
             "Mitigasi Risiko Teknis\nFallback parser deterministik saat API LLM timeout; cache WFS lokal untuk demo.",
             size=10.3, color=SLATE, line_spacing=1.25)
    add_notes(s11, "Tunjukkan target bimbingan ≥ 12 kali, milestone Sempro (Jan) → Semhas (Mei) → Ujian TA (Jun), serta kepatuhan UU PDP dan Perrek UNS 21/2026 (±45 detik).")

    # =========================================================================
    # SLIDE 12 — PENUTUP
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    set_bg(s12, SLATE)
    add_rect(s12, 0, 0, 0.22, 7.5, TEAL)
    add_rect(s12, 0.22, 0, 0.06, 7.5, AMBER)

    add_text(s12, 0.95, 1.35, 11.4, 0.95,
             "Terima Kasih atas Perhatian\nBapak dan Ibu Tim Penguji",
             size=34, bold=True, color=WHITE, line_spacing=1.2)
    add_rect(s12, 0.95, 2.95, 2.2, 0.06, AMBER)

    add_bullets(s12, 0.95, 3.35, 7.5, 2.3, [
        ("Purwarupa Live:", "https://terassolo.thearinazs.my.id (2.262 sel H3 Solo Raya)"),
        ("Fokus Eksekusi:", "LLM-to-Spatial Query deterministik, dummy listing multi-role, & evaluasi SUS."),
        ("Terbuka untuk Masukan:", "Siap menerima arahan guna menyempurnakan implementasi menuju Juni 2027."),
    ], size=14.5, color=RGBColor(0xE2, 0xE8, 0xF0), space_after=14)

    add_rect(s12, 9.0, 3.25, 3.45, 2.4, TEAL_DARK, TEAL_BORDER, 1.0, rounded=True)
    add_text(s12, 9.25, 3.55, 2.95, 1.85,
             "Dicky Candra Permana\nNIM V3424022\n\nD3 Teknik Informatika\nSekolah Vokasi UNS\nDesember 2026",
             size=13.5, color=WHITE, align=PP_ALIGN.CENTER, line_spacing=1.4)

    add_text(s12, 0.95, 6.55, 11.4, 0.4,
             "Wassalamualaikum warahmatullahi wabarakatuh  •  Sesi Tanya Jawab",
             size=12, color=TEAL_SOFT)
    add_notes(s12, "Tutup singkat, sebut URL purwarupa live, dan buka sesi tanya jawab penguji (±25 detik).")

    prs.save(str(OUT_PPTX))
    print(f"PPTX saved: {OUT_PPTX} ({OUT_PPTX.stat().st_size} bytes) | Slides: {len(prs.slides)}")


if __name__ == "__main__":
    build()
