# -*- coding: utf-8 -*-
"""把技术文档 v3 的 markdown 转成可打印 HTML（黑白配色），供 Edge 无头打印成 PDF。"""
import io
import os
import shutil
import sys

ROOT = r"C:\Users\elster\Documents\deepseek-harness\default-workspace\GrainCore"
sys.path.insert(0, os.path.join(ROOT, "tools"))
from build_docx_v2 import parse  # noqa: E402

DOCS = os.path.join(ROOT, "docs")
BUILD = os.path.join(DOCS, ".build")
IMG = os.path.join(BUILD, "img")
MD = os.path.join(DOCS, "技术文档-v4.md")

CSS = """
* { box-sizing: border-box; }
body { margin:0; font-family: "SimSun","宋体",serif; font-size:11.5pt; line-height:1.75; color:#1A1A1A; }
h1 { font-family:"SimHei","黑体",sans-serif; font-size:15pt; margin:16pt 0 8pt;
     border-left:4pt solid #1A1A1A; padding-left:8pt; page-break-after:avoid; }
h2 { font-family:"SimHei","黑体",sans-serif; font-size:12.5pt; margin:11pt 0 5pt; page-break-after:avoid; }
p { margin:3pt 0; text-indent:2em; text-align:justify; }
ul,ol { margin:4pt 0 4pt 1.4em; padding:0; }
li { margin:2pt 0; text-align:justify; }
table { width:100%; border-collapse:collapse; font-size:9pt; line-height:1.5; margin:7pt 0; }
th { background:#1A1A1A; color:#FFFFFF; font-family:"SimHei","黑体",sans-serif; font-weight:400;
     border:0.5pt solid #1A1A1A; padding:4pt 5pt; text-align:center; }
td { border:0.5pt solid #C9C9C9; padding:4pt 5pt; vertical-align:top; }
tr { page-break-inside:avoid; }
pre { font-family:"Consolas","Courier New",monospace; font-size:8.4pt; line-height:1.5; background:#F4F4F4;
      border-left:2pt solid #C9C9C9; padding:7pt 9pt; white-space:pre-wrap; word-break:break-all;
      margin:7pt 0; page-break-inside:avoid; }
img { display:block; margin:8pt auto 4pt; page-break-inside:avoid; }
.cover { height:240mm; display:flex; flex-direction:column; align-items:center; justify-content:center;
         page-break-after:always; text-align:center; }
.cover .name { font-family:"SimHei","黑体",sans-serif; font-size:30pt; letter-spacing:2pt; }
.cover .line { width:90mm; height:1.2pt; background:#1A1A1A; margin:20pt 0; }
.cover .kind { font-family:"SimHei","黑体",sans-serif; font-size:20pt; letter-spacing:6pt; }
.cover .meta { margin-top:24pt; font-size:10pt; line-height:2.1; }
"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def inline(s):
    out = esc(s)
    import re
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)


def cover():
    meta = [
        ("作品名称", "粮芯智酿 GrainCore（罐区智能值守）"),
        ("参赛赛题", "基于 OpenHarmony 的行业 AI 智能体原生应用创新挑战赛"),
        ("开发环境", "DevEco Studio 26.0 · OpenHarmony SDK · ArkTS / ArkUI"),
        ("运行环境", "OpenHarmony 6.0.0（API 20）· Python FastAPI 服务端"),
        ("文档版本", "V1.0　2026 年 11 月"),
        ("团队信息", "学校：__________　团队：__________　成员：__________"),
    ]
    rows = "".join(f"<div>{k}　：{v}</div>" for k, v in meta)
    return f"""
<div class="cover">
  <div class="name">粮油酿造罐区智能值守系统</div>
  <div class="line"></div>
  <div class="kind">技 术 文 档</div>
  <div class="meta">{rows}</div>
</div>"""


def main():
    md = io.open(MD, encoding="utf-8").read()
    os.makedirs(IMG, exist_ok=True)
    seq = {"n": 0}

    def localize(rel):
        """把相对 docs 的图片路径复制成 ASCII 文件名，避免打印时路径问题"""
        src = os.path.normpath(os.path.join(DOCS, rel))
        if not os.path.exists(src):
            return None
        seq["n"] += 1
        name = "img_%02d%s" % (seq["n"], os.path.splitext(src)[1].lower())
        shutil.copyfile(src, os.path.join(IMG, name))
        return "img/" + name

    body = []
    for kind, payload in parse(md):
        if kind == "title":
            continue
        if kind == "h1":
            body.append(f"<h1>{inline(payload)}</h1>")
        elif kind == "h2":
            body.append(f"<h2>{inline(payload)}</h2>")
        elif kind == "p":
            # 封面已承载标题与版本信息，正文里重复的这两行跳过
            if payload.startswith("基于 OpenHarmony 与 AI Agent") or payload.startswith("版本 1.0"):
                continue
            body.append(f"<p>{inline(payload)}</p>")
        elif kind == "ul":
            body.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in payload) + "</ul>")
        elif kind == "ol":
            body.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in payload) + "</ol>")
        elif kind == "code":
            body.append(f"<pre>{esc(payload)}</pre>")
        elif kind == "table":
            head, rows = payload[0], payload[1:]
            th = "".join(f"<th>{inline(c)}</th>" for c in head)
            trs = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows)
            body.append(f"<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>")
        elif kind == "image":
            alt, rel = payload
            dst = localize(rel)
            if dst:
                is_shot = "screenshots" in rel.replace("\\\\", "/")
                style = "width:40%;max-width:92mm" if is_shot else "width:78%;max-width:150mm"
                body.append(f'<img src="{dst}" style="{style}" />')
                body.append(f'<p style="text-align:center;text-indent:0;font-size:9pt;color:#3C3C3C">{inline(alt)}</p>')
            else:
                print("  !! missing:", rel)

    html = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"/>
<title>粮油酿造罐区智能值守系统 技术文档</title>
<style>{CSS}</style></head>
<body>
{cover()}
{''.join(body)}
</body></html>"""

    out = os.path.join(BUILD, "技术文档-v4.html")
    io.open(out, "w", encoding="utf-8").write(html)
    print(out, len(html))


if __name__ == "__main__":
    main()
