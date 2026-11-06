# -*- coding: utf-8 -*-
"""Build the GrainCore technical proposal .docx from the markdown sources."""
import io
import os
import re
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = r"C:\Users\elster\Documents\deepseek-harness\default-workspace\GrainCore"
GREEN = RGBColor(0x1F, 0x6B, 0x4A)
GREEN_D = RGBColor(0x12, 0x40, 0x2C)
INK = RGBColor(0x1C, 0x24, 0x21)
GREY = RGBColor(0x5A, 0x66, 0x60)
BODY_CN = "宋体"
BODY_EN = "Times New Roman"
HEAD_CN = "黑体"
MONO = "Consolas"


# ------------------------------------------------------------------ helpers
def set_font(run, cn=BODY_CN, en=BODY_EN, size=12, bold=False, color=INK):
    run.font.name = en
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), cn)
    rfonts.set(qn("w:ascii"), en)
    rfonts.set(qn("w:hAnsi"), en)


def add_runs(par, text, size=12, cn=BODY_CN, en=BODY_EN, color=INK):
    """Parse **bold** inline markers; backticks become monospace runs."""
    text = text.replace("`", "")
    for i, seg in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        if not seg:
            continue
        run = par.add_run(seg)
        set_font(run, cn, en, size, bold=(i % 2 == 1), color=color)


def shade(el, hexcolor):
    pr = el.get_or_add_tcPr() if hasattr(el, "get_or_add_tcPr") else el
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    pr.append(shd)


def para_shade(par, hexcolor):
    ppr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    ppr.append(shd)


def para_border(par, color="1F6B4A", size=12, side="left"):
    ppr = par._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    el = OxmlElement(f"w:{side}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(size))
    el.set(qn("w:space"), "8")
    el.set(qn("w:color"), color)
    borders.append(el)
    ppr.append(borders)


def field(par, instr):
    run = par.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = "1"
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
    run._r.append(f1); run._r.append(it); run._r.append(f2); run._r.append(t); run._r.append(f3)


# ------------------------------------------------------------------ parser
def parse(md_text):
    """Yield blocks: (kind, payload)."""
    lines = md_text.split("\n")
    i, n = 0, len(lines)
    while i < n:
        raw = lines[i]
        line = raw.rstrip()
        if not line.strip():
            i += 1
            continue
        if line.startswith("```"):
            lang = line[3:].strip()
            i += 1
            buf = []
            while i < n and not lines[i].startswith("```"):
                buf.append(lines[i].rstrip("\n"))
                i += 1
            i += 1
            yield ("code", "\n".join(buf))
            continue
        m = re.match(r"^!\[.*?\]\((.+?)\)", line)
        if m:
            yield ("image", m.group(1))
            i += 1
            continue
        if line.startswith("### "):
            yield ("h2", line[4:].strip())
            i += 1
            continue
        if line.startswith("## "):
            yield ("h1", line[3:].strip())
            i += 1
            continue
        if line.startswith("# "):
            yield ("title", line[2:].strip())
            i += 1
            continue
        if line.startswith("|") and line.count("|") >= 2:
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not re.fullmatch(r"[\s:\-]+", "".join(cells)):
                    rows.append(cells)
                i += 1
            yield ("table", rows)
            continue
        if line.startswith("> "):
            buf = []
            while i < n and lines[i].startswith(">"):
                buf.append(lines[i].lstrip("> ").rstrip())
                i += 1
            yield ("quote", "\n".join(buf))
            continue
        if re.match(r"^[-*] ", line):
            buf = []
            while i < n and re.match(r"^[-*] ", lines[i]):
                buf.append(lines[i][2:].strip())
                i += 1
            yield ("ul", buf)
            continue
        if re.match(r"^\d+\. ", line):
            buf = []
            while i < n and re.match(r"^\d+\. ", lines[i]):
                buf.append(lines[i].strip())
                i += 1
            yield ("ol", buf)
            continue
        buf = [line.strip()]
        i += 1
        while i < n and lines[i].strip() and not re.match(
                r"^(#|\||>|```|[-*] |\d+\. |!\[)", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        yield ("p", "".join(buf))


# ------------------------------------------------------------------ builders
def build_cover(doc):
    for _ in range(3):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("粮芯智酿")
    set_font(r, HEAD_CN, HEAD_CN, 40, True, GREEN)
    p.paragraph_format.space_after = Pt(4)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("GrainCore")
    set_font(r, BODY_EN, BODY_EN, 22, True, GREY)
    p.paragraph_format.space_after = Pt(30)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("基于 OpenHarmony 的粮油酿造行业")
    set_font(r, HEAD_CN, HEAD_CN, 18, False, INK)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("AI 智能体原生应用")
    set_font(r, HEAD_CN, HEAD_CN, 18, False, INK)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("技 术 方 案 文 档")
    set_font(r, HEAD_CN, HEAD_CN, 26, True, GREEN_D)
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(40)

    meta = [
        ("参赛赛题", "基于 OpenHarmony 的行业 AI 智能体原生应用创新挑战赛"),
        ("参赛阶段", "初赛 · 技术方案文档"),
        ("选题场景", "粮油酿造工业（粮食浸出车间 / 酿造发酵罐区）"),
        ("应用名称", "粮芯智酿 GrainCore"),
        ("包　　名", "com.graincore.liangxin"),
        ("文档版本", "V1.0"),
    ]
    table = doc.add_table(rows=len(meta), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for idx, (k, v) in enumerate(meta):
        row = table.rows[idx]
        row.cells[0].width = Cm(3.4)
        row.cells[1].width = Cm(10.6)
        c0 = row.cells[0].paragraphs[0]
        c0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r = c0.add_run(k)
        set_font(r, HEAD_CN, HEAD_CN, 10.5, False, GREY)
        c1 = row.cells[1].paragraphs[0]
        r = c1.add_run(v)
        set_font(r, BODY_CN, BODY_EN, 10.5, False, INK)

    doc.add_paragraph()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("以粮芯，守良心")
    set_font(r, HEAD_CN, HEAD_CN, 16, True, GREEN)
    p.paragraph_format.space_before = Pt(40)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("2026 年 11 月")
    set_font(r, BODY_CN, BODY_EN, 11, False, GREY)

    doc.add_page_break()


def build_toc(doc):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("目　　录")
    set_font(r, HEAD_CN, HEAD_CN, 18, True, GREEN)
    p.paragraph_format.space_after = Pt(18)

    p = doc.add_paragraph()
    field(p, 'TOC \\o "1-2" \\h \\z \\u')
    doc.add_page_break()


def add_heading(doc, text, level):
    style = "Heading 1" if level == 1 else "Heading 2"
    p = doc.add_paragraph(style=style)
    run = p.add_run(text)
    if level == 1:
        set_font(run, HEAD_CN, HEAD_CN, 16, True, GREEN_D)
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(8)
    else:
        set_font(run, HEAD_CN, HEAD_CN, 13.5, True, INK)
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    return p


def add_para(doc, text, indent=True, size=12):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(3)
    pf.space_after = Pt(3)
    if indent:
        pf.first_line_indent = Pt(size * 2)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    add_runs(p, text, size=size)
    return p


def add_bullets(doc, items):
    for it in items:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.45
        pf.left_indent = Pt(30)
        pf.first_line_indent = Pt(-12)
        pf.space_before = Pt(2)
        pf.space_after = Pt(2)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = p.add_run("• ")
        set_font(r, BODY_CN, BODY_EN, 12, False, GREEN)
        add_runs(p, it, size=12)


def add_ordered(doc, items):
    for it in items:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.45
        pf.left_indent = Pt(30)
        pf.first_line_indent = Pt(0)
        pf.space_before = Pt(2)
        pf.space_after = Pt(2)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_runs(p, it, size=12)


def add_quote(doc, text):
    for line in text.split("\n"):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.4
        pf.left_indent = Pt(24)
        pf.right_indent = Pt(12)
        pf.space_before = Pt(2)
        pf.space_after = Pt(2)
        para_shade(p, "F2F7F4")
        para_border(p, "1F6B4A", 12, "left")
        add_runs(p, line, size=10.5, color=RGBColor(0x24, 0x30, 0x2B))


def add_code(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.15
    pf.left_indent = Pt(12)
    pf.space_before = Pt(6)
    pf.space_after = Pt(8)
    para_shade(p, "F4F6F5")
    for i, line in enumerate(text.split("\n")):
        run = p.add_run(line)
        set_font(run, MONO, MONO, 9, False, RGBColor(0x22, 0x2A, 0x26))
        if i != len(text.split("\n")) - 1:
            run.add_break()


def add_table(doc, rows):
    if not rows:
        return
    ncol = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=ncol)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for ri, row in enumerate(rows):
        for ci in range(ncol):
            cell = table.cell(ri, ci)
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            txt = row[ci] if ci < len(row) else ""
            if ri == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = p.add_run(txt)
                set_font(r, HEAD_CN, HEAD_CN, 9.5, True, RGBColor(0xFF, 0xFF, 0xFF))
                shade(cell._tc, "1F6B4A")
            else:
                add_runs(p, txt, size=9.5)
    # spacing paragraph after table
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)
    sp.paragraph_format.line_spacing = 1.0
    r = sp.add_run("")
    set_font(r, BODY_CN, BODY_EN, 6)


def add_image(doc, rel_path):
    path = os.path.join(ROOT, rel_path.replace("/", os.sep))
    if not os.path.exists(path):
        print("  !! missing image:", path)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Cm(15.2))


def add_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("粮芯智酿 GrainCore · 技术方案　　")
    set_font(r, BODY_CN, BODY_EN, 9, False, GREY)
    r = p.add_run("第 ")
    set_font(r, BODY_CN, BODY_EN, 9, False, GREY)
    field(p, "PAGE")
    r = p.add_run(" 页")
    set_font(r, BODY_CN, BODY_EN, 9, False, GREY)


# ------------------------------------------------------------------ main
def main():
    md = ""
    for f in ["技术方案.md", "技术方案-part2.md"]:
        with io.open(os.path.join(ROOT, "docs", f), encoding="utf-8") as fh:
            md += fh.read() + "\n"

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = BODY_EN
    style.font.size = Pt(12)
    style._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_CN)

    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin, sec.bottom_margin = Cm(2.5), Cm(2.4)
    sec.left_margin, sec.right_margin = Cm(2.8), Cm(2.6)
    sec.different_first_page_header_footer = True
    add_footer(sec)

    build_cover(doc)
    build_toc(doc)

    chars = 0
    first_h1_done = False
    for kind, payload in parse(md):
        if kind == "title":
            continue  # cover handled separately
        if kind == "h1":
            add_heading(doc, payload, 1)
            chars += len(payload)
        elif kind == "h2":
            add_heading(doc, payload, 2)
            chars += len(payload)
        elif kind == "p":
            add_para(doc, payload)
            chars += len(payload)
        elif kind == "ul":
            add_bullets(doc, payload)
            chars += sum(len(x) for x in payload)
        elif kind == "ol":
            add_ordered(doc, payload)
            chars += sum(len(x) for x in payload)
        elif kind == "quote":
            add_quote(doc, payload)
            chars += len(payload)
        elif kind == "table":
            add_table(doc, payload)
            chars += sum(len(c) for r in payload for c in r)
        elif kind == "code":
            add_code(doc, payload)
        elif kind == "image":
            add_image(doc, payload)
        elif payload.startswith("assets/"):
            pass

    # image placeholders: markdown images were consumed as paragraphs -> handle here
    doc.save(os.path.join(ROOT, "docs", "粮芯智酿-技术方案-V1.0.docx"))
    print("chars(approx):", chars)


if __name__ == "__main__":
    main()
