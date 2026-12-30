#!/usr/bin/env python3
"""
Build Draft_Proposal_V3424022_v3.docx from Proposal_TA_LokaPas_V3424022.md,
following SV UNS TA formatting (A4 4-4-3-3, Times New Roman 12 pt, 1.5 spacing,
single-spaced 3-paragraph Ringkasan Proposal, native OMML Persamaan (3.1) for SUS,
NO Sumber: lines below tables/figures, automatic TOC/Daftar Tabel/Daftar Gambar),
then refresh fields and export Draft_Proposal_V3424022_v3.pdf via Word COM.
"""
import os
import pathlib
import re
import docx
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION_START
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.opc.constants import RELATIONSHIP_TYPE as RT

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
FIG_DIR = REPO_ROOT / "docs" / "proposal" / "figures"

MD_PATH = REPO_ROOT / "docs" / "proposal" / "Proposal_TA_TerasSolo_V3424022.md"
OUT_DOCX = REPO_ROOT / "Draft_Proposal_TerasSolo_V3424022.docx"
OUT_PDF = REPO_ROOT / "Draft_Proposal_TerasSolo_V3424022.pdf"
LOGO_PATH = FIG_DIR / "logo_uns.png"
FIG_3_1 = FIG_DIR / "terassolo_3_1_metode_pengembangan.png"
FIG_3_2 = FIG_DIR / "terassolo_3_2_arsitektur_sistem.png"
FIG_3_3 = FIG_DIR / "terassolo_3_3_jadwal_kerja.png"


def resolve_output_paths():
    """Avoid overwriting a file currently locked by Word (never taskkill Word)."""
    global OUT_DOCX, OUT_PDF
    try:
        if OUT_DOCX.exists():
            with open(OUT_DOCX, "ab"):
                pass
        if OUT_PDF.exists():
            with open(OUT_PDF, "ab"):
                pass
    except PermissionError:
        OUT_DOCX = REPO_ROOT / "Draft_Proposal_TerasSolo_V3424022_v2.docx"
        OUT_PDF = REPO_ROOT / "Draft_Proposal_TerasSolo_V3424022_v2.pdf"
        print(f"Target v3 locked; switching output to {OUT_DOCX.name} / {OUT_PDF.name}")

M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def set_font_all(rPr, font_name="Times New Roman", size_pt=12, bold=None, italic=None, color="000000"):
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rFonts.set(qn(f"w:{attr}"), font_name)
    for attr in ("asciiTheme", "hAnsiTheme", "cstheme", "eastAsiaTheme"):
        if qn(f"w:{attr}") in rFonts.attrib:
            del rFonts.attrib[qn(f"w:{attr}")]
    if size_pt is not None:
        val = str(int(round(size_pt * 2)))
        for tag in ("w:sz", "w:szCs"):
            el = rPr.find(qn(tag))
            if el is None:
                el = OxmlElement(tag)
                rPr.append(el)
            el.set(qn("w:val"), val)
    if color is not None:
        c = rPr.find(qn("w:color"))
        if c is None:
            c = OxmlElement("w:color")
            rPr.append(c)
        c.set(qn("w:val"), color)
    if bold is not None:
        b = rPr.find(qn("w:b"))
        if bold and b is None:
            rPr.append(OxmlElement("w:b"))
        elif not bold and b is not None:
            rPr.remove(b)
    if italic is not None:
        it = rPr.find(qn("w:i"))
        if italic and it is None:
            rPr.append(OxmlElement("w:i"))
        elif not italic and it is not None:
            rPr.remove(it)


def set_section_a4_4433(sec):
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(4.0)
    sec.left_margin = Cm(4.0)
    sec.bottom_margin = Cm(3.0)
    sec.right_margin = Cm(3.0)
    sec.header_distance = Cm(1.5)
    sec.footer_distance = Cm(1.5)


def set_pg_num_type(sec, fmt=None, start=None):
    sectPr = sec._sectPr
    pg = sectPr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sectPr.append(pg)
    if fmt:
        pg.set(qn("w:fmt"), fmt)
    if start is not None:
        pg.set(qn("w:start"), str(start))


def add_field(p, instr, placeholder="", font_name="Times New Roman", size_pt=12, bold=False, italic=False):
    r1 = p.add_run()
    set_font_all(r1._r.get_or_add_rPr(), font_name, size_pt, bold=bold, italic=italic)
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    fld1.set(qn("w:dirty"), "true")
    r1._r.append(fld1)

    r2 = p.add_run()
    set_font_all(r2._r.get_or_add_rPr(), font_name, size_pt, bold=bold, italic=italic)
    instr_el = OxmlElement("w:instrText")
    instr_el.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    instr_el.text = f" {instr} "
    r2._r.append(instr_el)

    r3 = p.add_run()
    set_font_all(r3._r.get_or_add_rPr(), font_name, size_pt, bold=bold, italic=italic)
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "separate")
    r3._r.append(fld2)

    if placeholder:
        r4 = p.add_run(placeholder)
        set_font_all(r4._r.get_or_add_rPr(), font_name, size_pt, bold=bold, italic=italic)

    r5 = p.add_run()
    set_font_all(r5._r.get_or_add_rPr(), font_name, size_pt, bold=bold, italic=italic)
    fld3 = OxmlElement("w:fldChar")
    fld3.set(qn("w:fldCharType"), "end")
    r5._r.append(fld3)


def add_page_number_footer(sec):
    sec.footer.is_linked_to_previous = False
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.first_line_indent = Cm(0)
    add_field(p, "PAGE", "", size_pt=11)


URL_RE = re.compile(r"(https?://\S+)")


def add_hyperlink_run(p, url, size_pt, bold=False, italic=False):
    r_id = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    set_font_all(rPr, "Times New Roman", size_pt, bold=bold, italic=italic, color="000000")
    r.append(rPr)
    t = OxmlElement("w:t")
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = url
    r.append(t)
    hyperlink.append(r)
    p._p.append(hyperlink)


def add_plain_run(p, s, size_pt, bold, italic):
    if not s:
        return
    pos = 0
    for m in URL_RE.finditer(s):
        if m.start() > pos:
            r = p.add_run(s[pos:m.start()])
            set_font_all(r._r.get_or_add_rPr(), "Times New Roman", size_pt, bold=bold, italic=italic)
        raw_url = m.group(1)
        clean_url = raw_url.rstrip(".,;)")
        trailing = raw_url[len(clean_url):]
        add_hyperlink_run(p, clean_url, size_pt, bold=bold, italic=italic)
        if trailing:
            r = p.add_run(trailing)
            set_font_all(r._r.get_or_add_rPr(), "Times New Roman", size_pt, bold=bold, italic=italic)
        pos = m.end()
    if pos < len(s):
        r = p.add_run(s[pos:])
        set_font_all(r._r.get_or_add_rPr(), "Times New Roman", size_pt, bold=bold, italic=italic)


def add_math_inline_runs(p, s, size_pt, bold):
    i = 0
    n = len(s)
    buf = []

    def flush():
        if buf:
            r = p.add_run("".join(buf))
            set_font_all(r._r.get_or_add_rPr(), "Times New Roman", size_pt, bold=bold, italic=False)
            buf.clear()

    while i < n:
        ch = s[i]
        if ch in ("_", "^") and i + 1 < n:
            flush()
            is_sup = (ch == "^")
            if s[i + 1] == "{":
                end = s.find("}", i + 2)
                if end == -1:
                    end = n
                part = s[i + 2:end]
                i = end + 1
            else:
                part = s[i + 1]
                i += 2
            r = p.add_run(part)
            set_font_all(r._r.get_or_add_rPr(), "Times New Roman", size_pt, bold=bold, italic=False)
            if is_sup:
                r.font.superscript = True
            else:
                r.font.subscript = True
        else:
            buf.append(ch)
            i += 1
    flush()


def add_formatted_runs(p, text, base_size=12, base_bold=False, base_italic=False, code_size=10.5):
    i = 0
    n = len(text)
    bold = base_bold
    italic = base_italic
    buf = []

    def flush():
        if buf:
            add_plain_run(p, "".join(buf), base_size, bold, italic)
            buf.clear()

    while i < n:
        if text[i] == "$":
            end = text.find("$", i + 1)
            if end != -1:
                flush()
                add_math_inline_runs(p, text[i + 1:end], base_size, bold)
                i = end + 1
                continue
        if text[i] == "`":
            end = text.find("`", i + 1)
            if end != -1:
                flush()
                r = p.add_run(text[i + 1:end])
                set_font_all(r._r.get_or_add_rPr(), "Consolas", code_size, bold=bold, italic=False)
                i = end + 1
                continue
        if text[i:i + 2] == "**":
            flush()
            bold = not bold
            i += 2
            continue
        if text[i] == "*":
            flush()
            italic = not italic
            i += 1
            continue
        buf.append(text[i])
        i += 1
    flush()


# ============================================================
# Native Editable Word OMML Builder for Persamaan (3.1) - SUS
# ============================================================
def _omml_r(text, roman=False):
    rPr_m = "<m:rPr><m:nor/></m:rPr>" if roman else ""
    safe = (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    return (
        f'<m:r>{rPr_m}<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" w:cs="Times New Roman"/>'
        f'<w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>'
        f'<m:t xml:space="preserve">{safe}</m:t></m:r>'
    )


def _omml_sub(base_xml, sub_xml):
    return f"<m:sSub><m:e>{base_xml}</m:e><m:sub>{sub_xml}</m:sub></m:sSub>"


def _omml_delim(inner_xml, beg="(", end=")"):
    return f'<m:d><m:dPr><m:begChr m:val="{beg}"/><m:endChr m:val="{end}"/></m:dPr><m:e>{inner_xml}</m:e></m:d>'


def _omml_nary(sub_xml, sup_xml, expr_xml, op="\u2211"):
    sup_hide = '<m:supHide m:val="1"/>' if not sup_xml else ""
    return (
        f'<m:nary><m:naryPr><m:chr m:val="{op}"/><m:limLoc m:val="undOvr"/>{sup_hide}</m:naryPr>'
        f'<m:sub>{sub_xml}</m:sub><m:sup>{sup_xml}</m:sup><m:e>{expr_xml}</m:e></m:nary>'
    )


def build_equation_omml(eq_num):
    if eq_num == "3.1":
        return (
            _omml_r("S")
            + _omml_r(" = 50 + ", True)
            + _omml_nary(
                _omml_r("k") + _omml_r(" = 1", True),
                _omml_r("5", True),
                _omml_sub(_omml_r("w"), _omml_r("k"))
                + _omml_delim(_omml_sub(_omml_r("s"), _omml_r("k")) + _omml_r(" \u2212 50", True)),
            )
        )
    if eq_num == "3.2":
        return (
            _omml_r("SUS = 2,5 \u00b7 ", True)
            + _omml_delim(
                _omml_nary(_omml_r("m \u2208 ganjil", True), "", _omml_delim(_omml_sub(_omml_r("r"), _omml_r("m")) + _omml_r(" \u2212 1", True)))
                + _omml_r(" + ", True)
                + _omml_nary(_omml_r("m \u2208 genap", True), "", _omml_delim(_omml_r("5 \u2212 ", True) + _omml_sub(_omml_r("r"), _omml_r("m")))),
                "[", "]"
            )
        )
    raise ValueError(f"Unexpected equation number: {eq_num}")


def add_equation_block(doc, eq_num):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    ))
    tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{int(14.0*567)}" w:type="dxa"/>'))

    widths = [Cm(12.5), Cm(1.5)]
    tr = tbl.rows[0]
    tr._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    for idx, cell in enumerate(tr.cells):
        cell.width = widths[idx]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        tcPr = cell._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(widths[idx].cm*567)}" w:type="dxa"/>'))
        tcPr.append(parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="60" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/><w:left w:w="40" w:type="dxa"/><w:right w:w="40" w:type="dxa"/></w:tcMar>'))

    omml_inner = build_equation_omml(eq_num)
    p_eq = tr.cells[0].paragraphs[0]
    p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_eq.paragraph_format.space_before = Pt(4)
    p_eq.paragraph_format.space_after = Pt(4)
    p_eq.paragraph_format.line_spacing = 1.15
    p_eq.paragraph_format.first_line_indent = Cm(0)
    omath_el = parse_xml(f'<m:oMath xmlns:m="{M_NS}" xmlns:w="{W_NS}">{omml_inner}</m:oMath>')
    p_eq._p.append(omath_el)

    p_num = tr.cells[1].paragraphs[0]
    p_num.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_num.paragraph_format.space_before = Pt(4)
    p_num.paragraph_format.space_after = Pt(4)
    p_num.paragraph_format.line_spacing = 1.15
    p_num.paragraph_format.first_line_indent = Cm(0)
    r_num = p_num.add_run(f"({eq_num})")
    set_font_all(r_num._r.get_or_add_rPr(), "Times New Roman", 12, bold=False)


def add_styled_table(doc, headers, rows, col_widths_cm=None):
    ncols = len(headers)
    total_w = 14.0
    if col_widths_cm is None:
        col_widths_cm = [total_w / ncols] * ncols

    tbl = doc.add_table(rows=1 + len(rows), cols=ncols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{int(total_w*567)}" w:type="dxa"/>'))
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="8" w:space="0" w:color="334155"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="334155"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '</w:tblBorders>'
    ))

    old_grid = tbl._tbl.find(qn("w:tblGrid"))
    if old_grid is not None:
        tbl._tbl.remove(old_grid)
    grid = OxmlElement("w:tblGrid")
    for w_cm in col_widths_cm:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(int(round(w_cm * 567))))
        grid.append(gc)
    tbl._tbl.insert(1, grid)

    all_rows = [headers] + rows
    for r_idx, row_data in enumerate(all_rows):
        tr = tbl.rows[r_idx]
        trPr = tr._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        is_header = (r_idx == 0)
        if is_header:
            trPr.append(OxmlElement("w:tblHeader"))

        for c_idx in range(ncols):
            val = row_data[c_idx] if c_idx < len(row_data) else ""
            cell = tr.cells[c_idx]
            cell.width = Cm(col_widths_cm[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            tcPr = cell._tc.get_or_add_tcPr()
            tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(round(col_widths_cm[c_idx]*567))}" w:type="dxa"/>'))
            tcPr.append(parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="50" w:type="dxa"/><w:bottom w:w="50" w:type="dxa"/><w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tcMar>'))
            if is_header:
                tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="E8EEF5"/>'))
            elif r_idx % 2 == 0:
                tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F8FAFC"/>'))

            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            p.paragraph_format.first_line_indent = Cm(0)
            if is_header or (c_idx == 0 and len(val) <= 3 and val.isdigit()):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (is_header or val.isdigit()) else WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_formatted_runs(p, val, base_size=10, base_bold=is_header, code_size=9.0)


def add_gantt_table(doc, rows):
    """Build standard 6-month block schedule table (Tabel 3.4, 8 cols without Target Luaran) with 2-row merged header."""
    col_widths_cm = [0.9, 7.1, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]  # sum = 14.0 cm
    ncols = len(col_widths_cm)
    total_w = sum(col_widths_cm)
    months = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun"]
    fill_map = {
        "[T]": "0F766E",  # tahap utama (teal)
        "[S]": "1D4ED8",  # Sprint 1-3 (blue)
        "[B]": "D97706",  # bimbingan rutin (amber)
    }

    tbl = doc.add_table(rows=2 + len(rows), cols=ncols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{int(round(total_w * 567))}" w:type="dxa"/>'))
    tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="8" w:space="0" w:color="1E293B"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="1E293B"/>'
        '<w:left w:val="single" w:sz="8" w:space="0" w:color="1E293B"/>'
        '<w:right w:val="single" w:sz="8" w:space="0" w:color="1E293B"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="94A3B8"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="94A3B8"/>'
        '</w:tblBorders>'
    ))

    old_grid = tbl._tbl.find(qn("w:tblGrid"))
    if old_grid is not None:
        tbl._tbl.remove(old_grid)
    grid = OxmlElement("w:tblGrid")
    for w_cm in col_widths_cm:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(int(round(w_cm * 567))))
        grid.append(gc)
    tbl._tbl.insert(1, grid)

    def _style_cell(cell, width_cm, fill_hex=None, pad_tb=48, pad_lr=60):
        cell.width = Cm(width_cm)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        tcPr = cell._tc.get_or_add_tcPr()
        for old_tag in ("w:tcW", "w:tcMar", "w:shd"):
            old_el = tcPr.find(qn(old_tag))
            if old_el is not None:
                tcPr.remove(old_el)
        tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(round(width_cm * 567))}" w:type="dxa"/>'))
        tcPr.append(parse_xml(
            f'<w:tcMar {nsdecls("w")}>'
            f'<w:top w:w="{pad_tb}" w:type="dxa"/><w:bottom w:w="{pad_tb}" w:type="dxa"/>'
            f'<w:left w:w="{pad_lr}" w:type="dxa"/><w:right w:w="{pad_lr}" w:type="dxa"/>'
            '</w:tcMar>'
        ))
        if fill_hex:
            tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>'))

    def _set_cell_text(cell, text, size_pt=9.5, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT, keep_next=False):
        p = cell.paragraphs[0]
        p.text = ""
        p.alignment = align
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.08
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.keep_with_next = keep_next
        if text:
            add_formatted_runs(p, text, base_size=size_pt, base_bold=bold, base_italic=italic, code_size=8.5)

    for hr_idx in (0, 1):
        trPr = tbl.rows[hr_idx]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        trPr.append(OxmlElement("w:tblHeader"))

    for c_idx, title_txt in [(0, "No"), (1, "Tahap / Kegiatan")]:
        c_merged = tbl.cell(0, c_idx).merge(tbl.cell(1, c_idx))
        _style_cell(c_merged, col_widths_cm[c_idx], fill_hex="E8EEF5", pad_tb=52, pad_lr=55)
        _set_cell_text(c_merged, title_txt, size_pt=9.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)

    c_span = tbl.cell(0, 2).merge(tbl.cell(0, 7))
    _style_cell(c_span, sum(col_widths_cm[2:8]), fill_hex="E8EEF5", pad_tb=45, pad_lr=30)
    _set_cell_text(c_span, "Waktu Pelaksanaan (2027)", size_pt=9.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)

    for m_i, m_lbl in enumerate(months):
        mc = tbl.cell(1, 2 + m_i)
        _style_cell(mc, col_widths_cm[2 + m_i], fill_hex="E8EEF5", pad_tb=40, pad_lr=15)
        _set_cell_text(mc, m_lbl, size_pt=9.0, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)

    for r_i, row_data in enumerate(rows):
        tr = tbl.rows[2 + r_i]
        trPr = tr._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        row_bg = "F8FAFC" if r_i % 2 == 1 else "FFFFFF"
        is_last = (r_i == len(rows) - 1)

        c0 = tr.cells[0]
        _style_cell(c0, col_widths_cm[0], fill_hex=row_bg, pad_tb=34, pad_lr=25)
        _set_cell_text(c0, row_data[0] if len(row_data) > 0 else "", size_pt=9.0, align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=(not is_last))

        c1 = tr.cells[1]
        _style_cell(c1, col_widths_cm[1], fill_hex=row_bg, pad_tb=34, pad_lr=60)
        _set_cell_text(c1, row_data[1] if len(row_data) > 1 else "", size_pt=9.0, align=WD_ALIGN_PARAGRAPH.LEFT, keep_next=(not is_last))

        for m_i in range(6):
            raw = (row_data[2 + m_i] if (2 + m_i) < len(row_data) else "").strip()
            block_fill = fill_map.get(raw, "FFFFFF")
            mc = tr.cells[2 + m_i]
            _style_cell(mc, col_widths_cm[2 + m_i], fill_hex=block_fill, pad_tb=34, pad_lr=10)
            _set_cell_text(mc, "", size_pt=9.0, align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=(not is_last))

    p_leg = doc.add_paragraph(style="Normal")
    p_leg.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_leg.paragraph_format.space_before = Pt(3)
    p_leg.paragraph_format.space_after = Pt(6)
    p_leg.paragraph_format.line_spacing = 1.0
    p_leg.paragraph_format.first_line_indent = Cm(0)
    r_leg = p_leg.add_run(
        "Keterangan: blok hijau = tahap utama; blok biru = pengembangan iteratif (Sprint 1–3); "
        "blok kuning = bimbingan rutin (≥ 12 kali)."
    )
    set_font_all(r_leg._r.get_or_add_rPr(), "Times New Roman", 9.5, bold=False, italic=True)


def add_spacer(doc, pts=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(pts)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.first_line_indent = Cm(0)


def configure_styles(doc):
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)

    normal = doc.styles["Normal"]
    set_font_all(normal.element.get_or_add_rPr(), "Times New Roman", 12, bold=False, italic=False)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)

    h1 = doc.styles["Heading 1"]
    set_font_all(h1.element.get_or_add_rPr(), "Times New Roman", 12, bold=True, italic=False)
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.paragraph_format.line_spacing = 1.15
    h1.paragraph_format.space_before = Pt(0)
    h1.paragraph_format.space_after = Pt(12)
    h1.paragraph_format.first_line_indent = Cm(0)
    h1.paragraph_format.keep_with_next = True

    h2 = doc.styles["Heading 2"]
    set_font_all(h2.element.get_or_add_rPr(), "Times New Roman", 12, bold=True, italic=False)
    h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h2.paragraph_format.line_spacing = 1.15
    h2.paragraph_format.space_before = Pt(7)
    h2.paragraph_format.space_after = Pt(2)
    h2.paragraph_format.first_line_indent = Cm(0)
    h2.paragraph_format.keep_with_next = True

    h3 = doc.styles["Heading 3"]
    set_font_all(h3.element.get_or_add_rPr(), "Times New Roman", 12, bold=True, italic=False)
    h3.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h3.paragraph_format.line_spacing = 1.15
    h3.paragraph_format.space_before = Pt(6)
    h3.paragraph_format.space_after = Pt(2)
    h3.paragraph_format.first_line_indent = Cm(0)
    h3.paragraph_format.keep_with_next = True

    for st_name in ("CaptionTabel", "CaptionGambar"):
        st = doc.styles.add_style(st_name, WD_STYLE_TYPE.PARAGRAPH)
        st.base_style = normal
        set_font_all(st.element.get_or_add_rPr(), "Times New Roman", 10.5, bold=False, italic=False)
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        st.paragraph_format.line_spacing = 1.15
        st.paragraph_format.first_line_indent = Cm(0)

    for lvl, ind_cm in [(1, 0.0), (2, 0.45), (3, 0.9)]:
        st_name = f"TOC {lvl}"
        try:
            st = doc.styles[st_name]
        except KeyError:
            st = doc.styles.add_style(st_name, WD_STYLE_TYPE.PARAGRAPH)
            st.base_style = normal
        set_font_all(st.element.get_or_add_rPr(), "Times New Roman", 10.5 if lvl > 1 else 11, bold=(lvl == 1), italic=False)
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        st.paragraph_format.line_spacing = 1.0
        st.paragraph_format.space_before = Pt(1 if lvl == 1 else 0)
        st.paragraph_format.space_after = Pt(0)
        st.paragraph_format.left_indent = Cm(ind_cm)
        st.paragraph_format.first_line_indent = Cm(0)


def add_caption(doc, style_name, label_prefix, number_str, title_text, keep_with_next=False):
    p = doc.add_paragraph(style=style_name)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10 if keep_with_next else 4)
    p.paragraph_format.space_after = Pt(4 if keep_with_next else 10)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.keep_with_next = keep_with_next

    r_lbl = p.add_run(f"{label_prefix} {number_str} ")
    set_font_all(r_lbl._r.get_or_add_rPr(), "Times New Roman", 10.5, bold=True)
    add_formatted_runs(p, title_text, base_size=10.5, base_bold=False, code_size=9.5)
    return p


def add_body_para(doc, text, indent_cm=1.25, line_spacing=1.5, space_after=0, space_before=0, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph(style="Normal")
    p.alignment = align
    p.paragraph_format.first_line_indent = Cm(indent_cm)
    p.paragraph_format.line_spacing = line_spacing
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    add_formatted_runs(p, text, base_size=12, code_size=10.5)
    return p


def add_list_item(doc, marker, text, hanging=0.65, left_indent=1.25):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(left_indent)
    p.paragraph_format.first_line_indent = Cm(-hanging)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r_m = p.add_run(f"{marker}\t")
    set_font_all(r_m._r.get_or_add_rPr(), "Times New Roman", 12, bold=False)
    add_formatted_runs(p, text, base_size=12, code_size=10.5)
    return p


def add_heading(doc, level, text, page_break_before=False):
    p = doc.add_paragraph(style=f"Heading {level}")
    if page_break_before:
        p.paragraph_format.page_break_before = True
    add_formatted_runs(p, text, base_size=12, base_bold=True, code_size=11)
    return p


def parse_md_table(lines):
    def split_row(ln):
        inner = ln.strip()
        if inner.startswith("|"):
            inner = inner[1:]
        if inner.endswith("|"):
            inner = inner[:-1]
        cells = []
        cur = []
        in_math = False
        idx = 0
        while idx < len(inner):
            ch = inner[idx]
            if ch == "$" and (idx == 0 or inner[idx - 1] != "\\"):
                in_math = not in_math
                cur.append(ch)
            elif ch == "|" and not in_math and (idx == 0 or inner[idx - 1] != "\\"):
                cells.append("".join(cur).strip())
                cur = []
            else:
                cur.append(ch)
            idx += 1
        cells.append("".join(cur).strip())
        return cells
    headers = split_row(lines[0])
    rows = [split_row(ln) for ln in lines[2:] if ln.strip().startswith("|")]
    return headers, rows


def build_docx():
    md_text = MD_PATH.read_text(encoding="utf-8")
    md_text = re.sub(r"^<!--.*?-->\s*", "", md_text, flags=re.S)

    doc = docx.Document()
    configure_styles(doc)

    # ============================================================
    # SECTION 0: HALAMAN SAMPUL (No page number)
    # ============================================================
    sec0 = doc.sections[0]
    set_section_a4_4433(sec0)
    sec0.different_first_page_header_footer = True

    TITLE_TEXT = (
        "RANCANG BANGUN TERASSOLO: SISTEM REKOMENDASI HUNIAN DAN INTELIJEN "
        "KAWASAN BERBASIS *NATURAL LANGUAGE QUERY*, DATA GEOSPASIAL, "
        "DAN ARSITEKTUR *MULTI-ROLE* DI WILAYAH SOLO RAYA"
    )

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.line_spacing = 1.15
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(14)
    p_title.paragraph_format.first_line_indent = Cm(0)
    add_formatted_runs(p_title, TITLE_TEXT, base_size=14, base_bold=True)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(6)
    p_sub.paragraph_format.space_after = Pt(28)
    p_sub.paragraph_format.first_line_indent = Cm(0)
    r = p_sub.add_run("PROPOSAL TUGAS AKHIR")
    set_font_all(r._r.get_or_add_rPr(), "Times New Roman", 12, bold=True)

    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_before = Pt(12)
    p_logo.paragraph_format.space_after = Pt(28)
    p_logo.paragraph_format.first_line_indent = Cm(0)
    p_logo.add_run().add_picture(str(LOGO_PATH), width=Cm(4.5))

    p_req = doc.add_paragraph()
    p_req.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_req.paragraph_format.line_spacing = 1.15
    p_req.paragraph_format.space_before = Pt(6)
    p_req.paragraph_format.space_after = Pt(28)
    p_req.paragraph_format.first_line_indent = Cm(0)
    r = p_req.add_run(
        "Diajukan sebagai rencana pelaksanaan Tugas Akhir untuk memenuhi sebagian\n"
        "persyaratan memperoleh gelar Ahli Madya"
    )
    set_font_all(r._r.get_or_add_rPr(), "Times New Roman", 12)

    for txt, bld, sa in [
        ("Disusun oleh", False, 6),
        ("Dicky Candra Permana", True, 2),
        ("V3424022", True, 44),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(sa)
        p.paragraph_format.first_line_indent = Cm(0)
        r = p.add_run(txt)
        set_font_all(r._r.get_or_add_rPr(), "Times New Roman", 12, bold=bld)

    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.line_spacing = 1.2
    p_inst.paragraph_format.space_before = Pt(12)
    p_inst.paragraph_format.space_after = Pt(0)
    p_inst.paragraph_format.first_line_indent = Cm(0)
    r = p_inst.add_run(
        "PROGRAM STUDI DIPLOMA TIGA TEKNIK INFORMATIKA\n"
        "SEKOLAH VOKASI\n"
        "UNIVERSITAS SEBELAS MARET\n"
        "SURAKARTA\n"
        "2026"
    )
    set_font_all(r._r.get_or_add_rPr(), "Times New Roman", 13, bold=True)

    # ============================================================
    # SECTION 1: BAGIAN AWAL (Lower-case Roman i, ii, iii, ...)
    # ============================================================
    sec1 = doc.add_section(WD_SECTION_START.NEW_PAGE)
    set_section_a4_4433(sec1)
    sec1.different_first_page_header_footer = False
    set_pg_num_type(sec1, fmt="lowerRoman", start=1)
    add_page_number_footer(sec1)

    p_hp = doc.add_paragraph()
    p_hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_hp.paragraph_format.space_after = Pt(14)
    p_hp.paragraph_format.first_line_indent = Cm(0)
    r = p_hp.add_run("HALAMAN PERSETUJUAN PROPOSAL")
    set_font_all(r._r.get_or_add_rPr(), "Times New Roman", 14, bold=True)

    p_ht = doc.add_paragraph()
    p_ht.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ht.paragraph_format.line_spacing = 1.15
    p_ht.paragraph_format.space_after = Pt(18)
    p_ht.paragraph_format.first_line_indent = Cm(0)
    add_formatted_runs(p_ht, TITLE_TEXT, base_size=12, base_bold=True)

    for txt, bld, sa in [
        ("Oleh", False, 6),
        ("Dicky Candra Permana", True, 2),
        ("NIM V3424022", True, 20),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(sa)
        p.paragraph_format.first_line_indent = Cm(0)
        r = p.add_run(txt)
        set_font_all(r._r.get_or_add_rPr(), "Times New Roman", 12, bold=bld)

    p_stmt = doc.add_paragraph()
    p_stmt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_stmt.paragraph_format.line_spacing = 1.5
    p_stmt.paragraph_format.space_after = Pt(28)
    p_stmt.paragraph_format.first_line_indent = Cm(0)
    r = p_stmt.add_run(
        "Proposal Tugas Akhir ini telah disetujui untuk diseminarkan di hadapan Tim Penguji "
        "Proposal Tugas Akhir Program Studi Diploma Tiga Teknik Informatika Sekolah Vokasi "
        "Universitas Sebelas Maret."
    )
    set_font_all(r._r.get_or_add_rPr(), "Times New Roman", 12)

    for txt, bld, sa in [
        ("Telah disetujui oleh:", False, 8),
        ("Pembimbing,", True, 56),
        ("Eko Harry Pratisto, S.T., M.Info.Tech., Ph.D.", True, 2),
        ("NIP. 1981112420130201", False, 4),
        ("Tanggal: Desember 2026", False, 0),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(sa)
        p.paragraph_format.first_line_indent = Cm(0)
        r = p.add_run(txt)
        set_font_all(r._r.get_or_add_rPr(), "Times New Roman", 12, bold=bld)

    # Ringkasan Proposal (3 paragraphs, single spacing, NO citations, 5 alphabetical keywords)
    add_heading(doc, 1, "RINGKASAN PROPOSAL", page_break_before=True)
    m_ring = re.search(r"# RINGKASAN PROPOSAL\s+(.*?)\s+\*\*Kata kunci:\*\*\s*(.+)", md_text, re.S)
    ring_raw = m_ring.group(1).strip()
    ring_paras = [p.strip() for p in re.split(r"\n\s*\n", ring_raw) if p.strip()]
    ring_kw = m_ring.group(2).strip().splitlines()[0].strip()

    for idx, rp in enumerate(ring_paras):
        sa = 10 if idx == len(ring_paras) - 1 else 6
        add_body_para(doc, rp, indent_cm=0, line_spacing=1.0, space_after=sa)

    p_kw = doc.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.line_spacing = 1.0
    p_kw.paragraph_format.first_line_indent = Cm(0)
    r_k = p_kw.add_run("Kata kunci: ")
    set_font_all(r_k._r.get_or_add_rPr(), "Times New Roman", 12, bold=True)
    add_formatted_runs(p_kw, ring_kw, base_size=12, base_bold=False)

    # Daftar Isi
    add_heading(doc, 1, "DAFTAR ISI", page_break_before=True)
    p_toc = doc.add_paragraph()
    p_toc.paragraph_format.line_spacing = 1.1
    p_toc.paragraph_format.first_line_indent = Cm(0)
    add_field(p_toc, 'TOC \\o "1-3" \\h \\z \\u', "[Perbarui Daftar Isi: Ctrl+A lalu F9]", size_pt=11, italic=True)

    # Daftar Tabel
    add_heading(doc, 1, "DAFTAR TABEL", page_break_before=True)
    p_lot = doc.add_paragraph()
    p_lot.paragraph_format.line_spacing = 1.1
    p_lot.paragraph_format.first_line_indent = Cm(0)
    add_field(p_lot, 'TOC \\h \\z \\t "CaptionTabel,1"', "[Perbarui Daftar Tabel: Ctrl+A lalu F9]", size_pt=11, italic=True)

    # Daftar Gambar
    add_heading(doc, 1, "DAFTAR GAMBAR", page_break_before=True)
    p_lof = doc.add_paragraph()
    p_lof.paragraph_format.line_spacing = 1.1
    p_lof.paragraph_format.first_line_indent = Cm(0)
    add_field(p_lof, 'TOC \\h \\z \\t "CaptionGambar,1"', "[Perbarui Daftar Gambar: Ctrl+A lalu F9]", size_pt=11, italic=True)

    # ============================================================
    # SECTION 2: BAB I - BAB III, DAFTAR PUSTAKA, LAMPIRAN (Arabic 1, 2, ...)
    # ============================================================
    sec2 = doc.add_section(WD_SECTION_START.NEW_PAGE)
    set_section_a4_4433(sec2)
    sec2.different_first_page_header_footer = False
    set_pg_num_type(sec2, fmt="decimal", start=1)
    add_page_number_footer(sec2)

    main_part = md_text[md_text.index("# BAB I PENDAHULUAN"):]
    lines = main_part.splitlines()

    TABLE_WIDTHS = {
        "2.1": [2.8, 3.6, 3.6, 4.0],
        "3.1": [3.8, 4.6, 5.6],
        "3.2": [3.3, 4.7, 6.0],
        "3.3": [2.9, 3.3, 4.2, 3.6],
        "3.4": [0.9, 7.1, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0],
    }

    in_bib = False
    in_lampiran = False
    first_bab = True
    force_next_page_break = False
    current_table_num = None
    i = 0
    n = len(lines)

    while i < n:
        ln = lines[i]
        s = ln.strip()

        if not s or s == "---":
            i += 1
            continue

        if s.startswith("# "):
            title = s[2:].strip()
            pbb = not first_bab
            first_bab = False
            in_bib = (title.upper() == "DAFTAR PUSTAKA")
            in_lampiran = (title.upper() == "LAMPIRAN")
            add_heading(doc, 1, title, page_break_before=pbb)
            i += 1
            continue

        if s.startswith("## "):
            add_heading(doc, 2, s[3:].strip())
            i += 1
            continue

        if s.startswith("### "):
            add_heading(doc, 3, s[4:].strip())
            i += 1
            continue

        m_tbl_cap = re.match(r"^\*\*Tabel (\d+\.\d+)\*\*\s*(.+)$", s)
        if m_tbl_cap:
            current_table_num = m_tbl_cap.group(1)
            p_cap = add_caption(doc, "CaptionTabel", "Tabel", current_table_num, m_tbl_cap.group(2).strip(), keep_with_next=True)
            if current_table_num == "3.4":
                p_cap.paragraph_format.page_break_before = True
            i += 1
            continue

        if s.startswith("|"):
            tbl_lines = []
            while i < n and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            headers, rows = parse_md_table(tbl_lines)
            if current_table_num == "3.4":
                add_gantt_table(doc, rows)
            else:
                widths = TABLE_WIDTHS.get(current_table_num)
                add_styled_table(doc, headers, rows, col_widths_cm=widths)
                add_spacer(doc, pts=6)
            continue

        m_fig_cap = re.match(r"^\*\*Gambar (\d+\.\d+)\*\*\s*(.+)$", s)
        if m_fig_cap:
            fnum = m_fig_cap.group(1)
            ftitle = m_fig_cap.group(2).strip()
            fig_map = {"3.1": FIG_3_1, "3.2": FIG_3_2, "3.3": FIG_3_3}
            fig_path = fig_map[fnum]
            is_fullpage = fnum in ("3.1", "3.2")
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if is_fullpage:
                p_img.paragraph_format.page_break_before = True
                p_img.paragraph_format.space_before = Pt(4)
                p_img.paragraph_format.space_after = Pt(6)
            else:
                p_img.paragraph_format.space_before = Pt(6)
                p_img.paragraph_format.space_after = Pt(4)
            p_img.paragraph_format.first_line_indent = Cm(0)
            p_img.paragraph_format.keep_with_next = True
            img_w = Cm(13.6) if fnum == "3.2" else Cm(14.0)
            p_img.add_run().add_picture(str(fig_path), width=img_w)

            add_caption(doc, "CaptionGambar", "Gambar", fnum, ftitle, keep_with_next=False)
            if is_fullpage:
                force_next_page_break = True
            i += 1
            continue

        # Safety guard: skip any accidental Sumber: note
        if s.startswith("*Sumber:"):
            raise ValueError(f"Unexpected Sumber line found in MD: {s}")

        m_eq = re.match(r"^\$\$.*\((\d+\.\d+)\)\s*\$\$$", s)
        if m_eq:
            add_equation_block(doc, m_eq.group(1))
            i += 1
            continue

        if in_bib:
            p_bib = doc.add_paragraph(style="Normal")
            p_bib.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p_bib.paragraph_format.left_indent = Cm(0.75)
            p_bib.paragraph_format.first_line_indent = Cm(-0.75)
            p_bib.paragraph_format.line_spacing = 1.0
            p_bib.paragraph_format.space_before = Pt(0)
            p_bib.paragraph_format.space_after = Pt(0)
            add_formatted_runs(p_bib, s, base_size=11, code_size=10)
            i += 1
            continue

        if s.startswith("- "):
            item_txt = s[2:].strip()
            if in_lampiran:
                p_l = doc.add_paragraph(style="Normal")
                p_l.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p_l.paragraph_format.left_indent = Cm(0.75)
                p_l.paragraph_format.first_line_indent = Cm(-0.75)
                p_l.paragraph_format.line_spacing = 1.5
                p_l.paragraph_format.space_after = Pt(6)
                add_formatted_runs(p_l, item_txt, base_size=12, code_size=10.5)
            else:
                add_list_item(doc, "\u2022", item_txt, hanging=0.55, left_indent=1.25)
            i += 1
            continue

        m_num = re.match(r"^(\d+\.)\s+(.+)$", s)
        if m_num:
            add_list_item(doc, m_num.group(1), m_num.group(2).strip(), hanging=0.65, left_indent=1.25)
            i += 1
            continue

        no_indent = s.startswith("Pada Persamaan (")
        p_body = add_body_para(doc, s, indent_cm=(0.0 if no_indent else 1.25), line_spacing=1.5)
        if force_next_page_break:
            p_body.paragraph_format.page_break_before = True
            force_next_page_break = False
        i += 1

    doc.save(str(OUT_DOCX))
    print(f"DOCX saved: {OUT_DOCX} ({OUT_DOCX.stat().st_size} bytes)")


def refresh_and_export_pdf():
    import win32com.client
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    wdoc = None
    try:
        wdoc = word.Documents.Open(str(OUT_DOCX))
        wdoc.Fields.Update()
        for toc in wdoc.TablesOfContents:
            toc.Update()
        wdoc.Repaginate()
        wdoc.Save()
        # 17 = wdExportFormatPDF
        wdoc.ExportAsFixedFormat(str(OUT_PDF), 17)
        pages = wdoc.ComputeStatistics(2)  # wdStatisticPages
        print(f"PDF exported: {OUT_PDF} ({OUT_PDF.stat().st_size} bytes) | Total pages: {pages}")
    finally:
        if wdoc is not None:
            wdoc.Close(False)
        word.Quit()


if __name__ == "__main__":
    resolve_output_paths()
    build_docx()
    refresh_and_export_pdf()
