# -*- coding: utf-8 -*-
"""Build a print-ready HTML from the markdown sources, then print it to PDF via Edge/CDP."""
import io
import os
import re
import shutil
import sys

ROOT = r"C:\Users\elster\Documents\deepseek-harness\default-workspace\GrainCore"
sys.path.insert(0, os.path.join(ROOT, "tools"))
from build_docx import parse  # reuse the markdown parser  # noqa: E402

DOCS = os.path.join(ROOT, "docs")
BUILD = os.path.join(DOCS, ".build")
IMG = os.path.join(BUILD, "img")

CSS = """
* { box-sizing: border-box; }
body { margin:0; font-family: "SimSun","宋体",serif; font-size:12pt; line-height:1.75; color:#1C2421; }
h1 { font-family:"SimHei","黑体",sans-serif; font-size:15.5pt; color:#12402C; margin:16pt 0 8pt;
     border-left:5pt solid #1F6B4A; padding-left:8pt; page-break-after:avoid; }
h2 { font-family:"SimHei","黑体",sans-serif; font-size:13pt; color:#1C2421; margin:12pt 0 5pt; page-break-after:avoid; }
p { margin:3pt 0; text-indent:2em; text-align:justify; }
ul,ol { margin:4pt 0 4pt 1.4em; padding:0; }
li { margin:2pt 0; text-align:justify; }
table { width:100%; border-collapse:collapse; font-size:9.2pt; line-height:1.5; margin:8pt 0; }
th { background:#1F6B4A; color:#fff; font-family:"SimHei","黑体",sans-serif; font-weight:400;
     border:0.5pt solid #7FA48F; padding:4pt 5pt; text-align:center; }
td { border:0.5pt solid #C9D6CE; padding:4pt 5pt; vertical-align:top; }
tr { page-break-inside:avoid; }
pre { font-family:"Consolas","Courier New",monospace; font-size:8.6pt; line-height:1.5; background:#F4F6F5;
      border-left:3pt solid #C3D3C9; padding:7pt 9pt; white-space:pre-wrap; word-break:break-all;
      margin:8pt 0; page-break-inside:avoid; }
blockquote { margin:8pt 0; padding:7pt 11pt; background:#F2F7F4; border-left:3pt solid #1F6B4A; font-size:10.4pt; }
code { font-family:"Consolas","Courier New",monospace; font-size:0.9em; background:#F1F4F2; padding:0 2pt; border-radius:2pt; }blockquote p { text-indent:0; margin:2pt 0; }
img { width:100%; display:block; margin:9pt auto 4pt; page-break-inside:avoid; }
.cover { height:240mm; display:flex; flex-direction:column; align-items:center; justify-content:center;
         page-break-after:always; text-align:center; }
.cover .name { font-family:"SimHei","黑体",sans-serif; font-size:40pt; color:#1F6B4A; letter-spacing:4pt; }
.cover .en { font-family:"Segoe UI",sans-serif; font-size:20pt; color:#6E7B75; letter-spacing:2pt; margin-top:6pt; }
.cover .line { width:120mm; height:2pt; background:#E8B33A; margin:22pt 0; }
.cover .sub { font-family:"SimHei","黑体",sans-serif; font-size:17pt; line-height:2; }
.cover .kind { font-family:"SimHei","黑体",sans-serif; font-size:24pt; color:#12402C; letter-spacing:6pt; margin-top:10pt; }
.cover .meta { margin-top:26pt; font-size:10.5pt; color:#3A4642; line-height:2.1; }
.cover .slogan { margin-top:34pt; font-family:"SimHei","黑体",sans-serif; font-size:16pt; color:#1F6B4A; letter-spacing:3pt; }
.cover .date { margin-top:10pt; font-size:10.5pt; color:#6E7B75; }
"""


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def inline(s):
    out = esc(s)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)


def cover():
    meta = [
        ("参赛赛题", "基于 OpenHarmony 的行业 AI 智能体原生应用创新挑战赛"),
        ("参赛阶段", "初赛 · 技术方案文档"),
        ("选题场景", "粮油酿造工业（粮食浸出车间 / 酿造发酵罐区）"),
        ("应用名称", "粮芯智酿 GrainCore"),
        ("包　　名", "com.graincore.liangxin"),
        ("文档版本", "V1.0"),
    ]
    rows = "".join(
        f'<div>{k}　：{v}</div>' for k, v in meta)
    return f"""
<div class="cover">
  <div class="name">粮芯智酿</div>
  <div class="en">GrainCore</div>
  <div class="line"></div>
  <div class="sub">基于 OpenHarmony 的粮油酿造行业<br/>AI 智能体原生应用</div>
  <div class="kind">技术方案</div>
  <div class="meta">{rows}</div>
  <div class="slogan">以粮芯，守良心</div>
  <div class="date">2026 年 11 月</div>
</div>"""


def main():
    md = ""
    for f in ["技术方案.md", "技术方案-part2.md"]:
        with io.open(os.path.join(DOCS, f), encoding="utf-8") as fh:
            md += fh.read() + "\n"

    os.makedirs(IMG, exist_ok=True)
    fig_map = {}
    src_dir = os.path.join(ROOT, "assets", "diagrams")
    for name in os.listdir(src_dir):
        if name.lower().endswith(".png"):
            dst = "fig1.png" if name.startswith("fig1") else "fig2.png" if name.startswith("fig2") else "fig3.png"
            shutil.copyfile(os.path.join(src_dir, name), os.path.join(IMG, dst))
            fig_map[name] = dst

    body = []
    for kind, payload in parse(md):
        if kind == "title":
            continue
        if kind == "h1":
            body.append(f"<h1>{inline(payload)}</h1>")
        elif kind == "h2":
            body.append(f"<h2>{inline(payload)}</h2>")
        elif kind == "p":
            body.append(f"<p>{inline(payload)}</p>")
        elif kind == "ul":
            body.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in payload) + "</ul>")
        elif kind == "ol":
            body.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in payload) + "</ol>")
        elif kind == "quote":
            body.append("<blockquote>" + "".join(f"<p>{inline(x)}</p>" for x in payload.split("\n")) + "</blockquote>")
        elif kind == "code":
            body.append(f"<pre>{esc(payload)}</pre>")
        elif kind == "table":
            head = payload[0]
            rows = payload[1:]
            th = "".join(f"<th>{inline(c)}</th>" for c in head)
            trs = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows)
            body.append(f"<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>")
        elif kind == "image":
            rel = payload.replace("\\", "/")
            name = os.path.basename(rel)
            dst = fig_map.get(name)
            if dst:
                body.append(f'<img src="img/{dst}" />')
            else:
                print("  !! unmatched image:", rel)

    html = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"/>
<title>粮芯智酿 GrainCore 技术方案</title>
<style>{CSS}</style></head>
<body>
{cover()}
{''.join(body)}
</body></html>"""

    out_html = os.path.join(BUILD, "技术方案.html")
    with io.open(out_html, "w", encoding="utf-8") as fh:
        fh.write(html)
    print("html:", out_html, len(html))


if __name__ == "__main__":
    main()
