#!/usr/bin/env python3
"""Render every manifest html to a png with headless Brave, at exact terminal size."""
import json
import os
import re
import subprocess
import sys
import tempfile
import shutil

from PIL import Image

BUILD = "/home/honeypot/Univeristy_Data/IS(L)/_build"
SHELL = "/usr/sbin/brave"
CELL_W, CELL_H, PAD, TITLEBAR = 7.82, 16.8, 10, 30


def render(html_path, png_path):
    src = open(html_path, encoding="utf-8").read()
    m = re.search(r"cols:\s*(\d+),\s*rows:\s*(\d+)", src)
    cols, rows = int(m.group(1)), int(m.group(2))
    width = int(cols * CELL_W + 2 * PAD + 4)
    height = int(rows * CELL_H + 2 * PAD + TITLEBAR + 6)
    tmp = tempfile.mkdtemp(prefix="termshot_")
    full = os.path.join(tmp, "full.png")
    try:
        proc = subprocess.run(
            [SHELL, "--headless", "--disable-gpu", "--no-sandbox",
             f"--window-size={width},{height}",
             f"--screenshot={full}", f"file://{html_path}"],
            capture_output=True, text=True, timeout=120)
        if proc.returncode != 0 or not os.path.exists(full):
            return f"brave failed: {proc.stderr.strip()[:200]}"
        im = Image.open(full)
        if im.size != (width, height):
            bbox = im.convert("L").getbbox() or (0, 0, im.width, im.height)
            im = im.crop(bbox)
        # the Brave window overshoots the terminal div by ~16px; trim the
        # white page strip below the dark window (keep 2px of rounded edge)
        px = im.convert('RGB')
        w, h = px.size
        last_dark = h - 1
        while last_dark > 0 and sum(px.getpixel((w // 2, last_dark))) > 200:
            last_dark -= 1
        if last_dark < h - 1:
            im = im.crop((0, 0, w, last_dark + 1))
        im.save(png_path)
        return None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


manifest = json.load(open(os.path.join(BUILD, "shots", "manifest.json")))
fail = 0
for i, m in enumerate(manifest, 1):
    html = m["page"]
    png = html.replace(".png", ".html").replace(".html", ".png")
    err = render(html, png)
    if err:
        fail += 1
        print(f"FAIL {m['name']}: {err}")
    else:
        print(f"[{i}/{len(manifest)}] {m['name']} {Image.open(png).size}")
sys.exit(1 if fail else 0)
