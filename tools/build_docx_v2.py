# -*- coding: utf-8 -*-
"""Build the student-facing technical document .docx from docs/技术文档.md."""
import io
import os
import re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = r"C:\Users\elster\Documents\deepseek-harness\default-workspace\GrainCore"
MD = os.path.join(ROOT, "docs", "技术文档-v4.md")
OUT = os.path.join(ROOT, "docs", "技术文档-v4.docx")

GREEN = RGBColor(0x1A, 0x1A, 0x1A)
INK = RGBColor(0x1A, 0x1A, 0x1A)
GREY = RGBColor(0x1A, 0x1A, 0x1A)
BODY_CN, BODY_EN, HEAD_CN, MONO = "宋体", "Times New Roman", "黑体", "Consolas"


def set_font(run, cn=BODY_CN, en=BODY_EN, size=12, bold=False, color=INK):
    run.font.name = en
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    rf.set(qn("w:eastAsia"), cn)
    rf.set(qn("w:ascii"), en)
    rf.set(qn("w:hAnsi"), en)


def add_runs(par, text, size=12, color=INK):
    text = text.replace("`", "")
    for i, seg in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        if not seg:
            continue
        r = par.add_run(seg)
        set_font(r, BODY_CN, BODY_EN, size, bold=(i % 2 == 1), color=color)


def shade_para(par, hexcolor):
    ppr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    ppr.append(shd)


def shade_cell(cell, hexcolor):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcpr.append(shd)


def parse(md):
    lines = md.split("\n")
    i, n = 0, len(lines)
    while i < n:
        raw = lines[i]
        line = raw.rstrip()
        if not line.strip() or line.strip() == "---":
            i += 1
            continue
        if line.startswith("```"):
            i += 1
            buf = []
            while i < n and not lines[i].startswith("```"):
                buf.append(lines[i].rstrip())
                i += 1
            i += 1
            yield ("code", "\n".join(buf))
            continue
        m = re.match(r"^!\[(.*?)\]\((.+?)\)", line)
        if m:
            yield ("image", (m.group(1), m.group(2)))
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
        if line.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not re.fullmatch(r"[\s:\-]+", "".join(cells)):
                    rows.append(cells)
                i += 1
            yield ("table", rows)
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
        while i < n and lines[i].strip() and not re.match(r"^[#|`]|^!\[|^[-*] |^\d+\. ", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        yield ("p", "".join(buf))


def build():
    md = io.open(MD, encoding="utf-8").read()
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = BODY_EN
    st.font.size = Pt(12)
    st._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_CN)

    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.top_margin, sec.bottom_margin = Cm(2.5), Cm(2.4)
    sec.left_margin, sec.right_margin = Cm(2.8), Cm(2.6)

    # 封面
    for _ in range(5):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("粮油酿造罐区")
    set_font(r, HEAD_CN, HEAD_CN, 26, True, RGBColor(0x1A, 0x1A, 0x1A))
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("智能值守系统")
    set_font(r, HEAD_CN, HEAD_CN, 26, True, RGBColor(0x1A, 0x1A, 0x1A))
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("——基于 OpenHarmony 与 AI Agent 的行业原生应用")
    set_font(r, HEAD_CN, HEAD_CN, 14, False, GREY)
    p.paragraph_format.space_before = Pt(10)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("技 术 文 档")
    set_font(r, HEAD_CN, HEAD_CN, 22, True, GREEN)
    p.paragraph_format.space_before = Pt(40)
    p.paragraph_format.space_after = Pt(60)

    meta = [
        ("作品名称", "粮芯智酿 GrainCore（罐区智能值守）"),
        ("参赛赛题", "基于 OpenHarmony 的行业 AI 智能体原生应用创新挑战赛"),
        ("开发环境", "DevEco Studio 26.0 · OpenHarmony SDK · ArkTS / ArkUI"),
        ("运行环境", "OpenHarmony 6.0.0（API 20）· Python FastAPI 服务端"),
        ("文档版本", "V1.0　2026 年 11 月"),
        ("团队信息", "学校：__________　团队：__________　成员：__________"),
    ]
    t = doc.add_table(rows=len(meta), cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (k, v) in enumerate(meta):
        c0, c1 = t.rows[i].cells
        c0.width, c1.width = Cm(3.2), Cm(11.0)
        r = c0.paragraphs[0].add_run(k)
        set_font(r, HEAD_CN, HEAD_CN, 10.5, False, GREY)
        r = c1.paragraphs[0].add_run(v)
        set_font(r, BODY_CN, BODY_EN, 10.5, False, INK)

    doc.add_page_break()

    # 正文
    for kind, payload in parse(md):
        if kind == "title":
            continue
        if kind == "h1":
            h = doc.add_paragraph()
            r = h.add_run(payload)
            set_font(r, HEAD_CN, HEAD_CN, 16, True, RGBColor(0x1A, 0x1A, 0x1A))
            h.paragraph_format.space_before = Pt(16)
            h.paragraph_format.space_after = Pt(8)
            h.paragraph_format.keep_with_next = True
        elif kind == "h2":
            h = doc.add_paragraph()
            r = h.add_run(payload)
            set_font(r, HEAD_CN, HEAD_CN, 13, True, INK)
            h.paragraph_format.space_before = Pt(10)
            h.paragraph_format.space_after = Pt(5)
            h.paragraph_format.keep_with_next = True
        elif kind == "p":
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.line_spacing = 1.5
            pf.first_line_indent = Pt(24)
            pf.space_before = Pt(3)
            pf.space_after = Pt(3)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_runs(p, payload)
        elif kind == "ul":
            for it in payload:
                p = doc.add_paragraph()
                pf = p.paragraph_format
                pf.line_spacing = 1.45
                pf.left_indent = Pt(28)
                pf.first_line_indent = Pt(-12)
                pf.space_before = Pt(2)
                pf.space_after = Pt(2)
                r = p.add_run("• ")
                set_font(r, BODY_CN, BODY_EN, 12, False, GREEN)
                add_runs(p, it)
        elif kind == "ol":
            for it in payload:
                p = doc.add_paragraph()
                pf = p.paragraph_format
                pf.line_spacing = 1.45
                pf.left_indent = Pt(28)
                pf.space_before = Pt(2)
                pf.space_after = Pt(2)
                add_runs(p, it)
        elif kind == "code":
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.line_spacing = 1.15
            pf.left_indent = Pt(10)
            pf.space_before = Pt(6)
            pf.space_after = Pt(8)
            shade_para(p, "F2F2F2")
            for i, ln in enumerate(payload.split("\n")):
                r = p.add_run(ln)
                set_font(r, MONO, MONO, 8.5, False, RGBColor(0x1A, 0x1A, 0x1A))
                if i != len(payload.split("\n")) - 1:
                    r.add_break()
        elif kind == "table":
            rows = payload
            ncol = max(len(r) for r in rows)
            tb = doc.add_table(rows=len(rows), cols=ncol)
            tb.style = "Table Grid"
            tb.alignment = WD_TABLE_ALIGNMENT.CENTER
            for ri, row in enumerate(rows):
                for ci in range(ncol):
                    cell = tb.cell(ri, ci)
                    pp = cell.paragraphs[0]
                    pp.paragraph_format.space_before = Pt(2)
                    pp.paragraph_format.space_after = Pt(2)
                    pp.paragraph_format.line_spacing = 1.1
                    txt = row[ci] if ci < len(row) else ""
                    if ri == 0:
                        pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        r = pp.add_run(txt)
                        set_font(r, HEAD_CN, HEAD_CN, 9, True, RGBColor(0xFF, 0xFF, 0xFF))
                        shade_cell(cell, "1A1A1A")
                    else:
                        add_runs(pp, txt, size=9)
            sp = doc.add_paragraph()
            sp.paragraph_format.line_spacing = 1.0
            set_font(sp.add_run(""), BODY_CN, BODY_EN, 6)
        elif kind == "image":
            alt, rel = payload
            path = os.path.normpath(os.path.join(os.path.dirname(MD), rel))
            pic = doc.add_paragraph()
            pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pic.paragraph_format.space_before = Pt(6)
            pic.paragraph_format.space_after = Pt(2)
            if os.path.exists(path):
                pic.add_run().add_picture(path, width=Cm(7.2))
            else:
                pic.add_run("[缺图] " + path)
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap.paragraph_format.space_after = Pt(10)
            r = cap.add_run(alt)
            set_font(r, BODY_CN, BODY_EN, 9, False, GREY)

    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
