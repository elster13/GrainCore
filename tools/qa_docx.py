# -*- coding: utf-8 -*-
import re
import docx

p = r"C:\Users\elster\Documents\deepseek-harness\default-workspace\GrainCore\docs\粮芯智酿-技术方案-V1.0.docx"
d = docx.Document(p)
paras = [x.text for x in d.paragraphs]
txt = "\n".join(paras)

bad_star = [t for t in paras if "**" in t]
bad_tick = [t for t in paras if "`" in t]
print("paragraphs", len(paras), "tables", len(d.tables), "images", len(d.inline_shapes))
print("chars(no space)", len(re.sub(r"\s", "", txt)))
print("has ** :", len(bad_star))
for b in bad_star[:3]:
    print("   ", b[:70])
print("has backtick :", len(bad_tick))
for b in bad_tick[:3]:
    print("   ", b[:70])
