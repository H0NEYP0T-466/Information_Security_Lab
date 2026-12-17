#!/usr/bin/env python3
"""
Render the console output of the three Week 10 tasks as terminal screenshots.
Plain terminal look - dark background, monospace text, one command line at the top.
Uses Pillow only (no browser, no external services).
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "shots")
os.makedirs(OUT, exist_ok=True)

FONT_PATH = "/home/honeypot/.local/share/fonts/JetBrains/JetBrainsMonoNerdFont-Regular.ttf"
if not os.path.exists(FONT_PATH):
    FONT_PATH = "/usr/share/fonts/TTF/JetBrainsMono-Regular.ttf"

FS = 22
font = ImageFont.truetype(FONT_PATH, FS)

BG = (24, 26, 30)
BAR = (38, 41, 46)
FG = (222, 226, 232)
DIM = (150, 156, 166)
PROMPT = (140, 200, 140)

PAD = 26
BAR_H = 40
LH = int(FS * 1.45)

meta = {}

jobs = [
    ("out1.txt", "shot_task1.png", "python3 task1_elgamal.py"),
    ("out2.txt", "shot_task2.png", "python3 task2_k_reuse_attack.py"),
    ("out3.txt", "shot_task3.png", "python3 task3_random_k.py"),
]

for src, dst, cmd in jobs:
    with open(os.path.join(HERE, src), encoding="utf-8") as f:
        lines = f.read().rstrip("\n").split("\n")

    prompt = "fezan@arch:~/IS(L)/LAB 10/solution$ " + cmd
    all_lines = [prompt] + lines + ["fezan@arch:~/IS(L)/LAB 10/solution$ "]

    width = int(max(font.getlength(l) for l in all_lines)) + PAD * 2
    width = max(width, 900)
    height = BAR_H + PAD * 2 + LH * len(all_lines)

    img = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(img)

    # title bar
    d.rectangle([0, 0, width, BAR_H], fill=BAR)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        cx = 22 + i * 26
        d.ellipse([cx - 7, BAR_H // 2 - 7, cx + 7, BAR_H // 2 + 7], fill=col)
    d.text((110, BAR_H // 2 - FS // 2 - 1), "Terminal - Week 10", font=font,
           fill=(200, 205, 212))

    y = BAR_H + PAD
    for idx, line in enumerate(all_lines):
        colour = PROMPT if idx == 0 or idx == len(all_lines) - 1 else FG
        d.text((PAD, y), line, font=font, fill=colour)
        y += LH

    path = os.path.join(OUT, dst)
    img.save(path)
    meta[dst] = {"bar_h": BAR_H, "pad": PAD, "lh": LH, "width": width, "height": height}
    print("wrote", path, img.size)

import json
with open(os.path.join(OUT, "layout.json"), "w") as f:
    json.dump(meta, f, indent=2)
print("layout written")
