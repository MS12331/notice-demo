# -*- coding: utf-8 -*-
"""check_deck.py — 无渲染器条件下的版面自检：估算文字溢出与越界"""
import math
import sys
from pptx import Presentation
from pptx.util import Emu

PPTX = r"C:\Users\weijinlin\WorkBuddy\2026-10-28-19-22-21\outputs\notice-demo\通知行动项-路演.pptx"
EMU_PX = 9525.0  # 1px = 9525 EMU


def px(emu):
    return emu / EMU_PX


def cjk_width(ch):
    return 1.0 if ord(ch) > 0x2E80 else 0.56


prs = Presentation(PPTX)
problems = []

for idx, slide in enumerate(prs.slides, start=1):
    for sh in slide.shapes:
        if not sh.has_text_frame:
            continue
        tf = sh.text_frame
        raw = tf.text
        if not raw.strip():
            continue
        w = px(sh.width)
        h = px(sh.height)
        # 取首段字号作为估算基准
        sizes, lines_total = [], []
        for p in tf.paragraphs:
            txt = "".join(r.text for r in p.runs)
            if not txt:
                continue
            size = max([(r.font.size.pt / 0.75 if r.font.size else 18) for r in p.runs] or [18])
            ls = p.line_spacing or 1.35
            line_w = sum(cjk_width(c) for c in txt) * size
            wrapped = max(1, math.ceil(line_w / max(w, 1)))
            lines_total.append(wrapped * size * ls)
            sizes.append(size)
        need = sum(lines_total)
        if need > h + 6:
            problems.append((idx, round(need), round(h), raw[:34].replace("\n", " ")))

print(f"页数: {len(prs.slides)}")
if not problems:
    print("未发现明显的文字溢出风险")
else:
    print(f"疑似溢出 {len(problems)} 处：")
    for p in problems:
        print(f"  P{p[0]:02d}  需要≈{p[1]}px 实际{p[2]}px  「{p[3]}…」")
