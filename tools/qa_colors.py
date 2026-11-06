# -*- coding: utf-8 -*-
import collections
import re
import zipfile

P = r"C:\Users\elster\Documents\deepseek-harness\default-workspace\GrainCore\docs\技术文档-v3.docx"
z = zipfile.ZipFile(P)
x = z.read("word/document.xml").decode("utf-8")

colors = collections.Counter(re.findall(r'w:color w:val="([0-9A-Fa-f]{6})"', x))
fills = collections.Counter(re.findall(r'w:fill="([0-9A-Fa-f]{6})"', x))
print("font colors:", dict(colors))
print("shading:", dict(fills))
print("images:", len([n for n in z.namelist() if n.startswith("word/media/")]))
