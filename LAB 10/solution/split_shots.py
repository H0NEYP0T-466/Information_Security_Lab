#!/usr/bin/env python3
"""
Pre-split the terminal screenshots so each piece fits on one printed page,
and write a manifest that the .docx builder reads.
Run with the SYSTEM python (it has Pillow):  python3 split_shots.py
"""

import json
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
MAX_RATIO = 1.28          # height / width allowed at 6.4 in wide on an A4 page

with open(os.path.join(SHOTS, "layout.json")) as f:
    LAYOUT = json.load(f)

manifest = {}
for name in ("shot_task1.png", "shot_task2.png", "shot_task3.png"):
    path = os.path.join(SHOTS, name)
    im = Image.open(path)
    w, h = im.size
    pieces = []
    if h / w <= MAX_RATIO:
        pieces.append(name)
    else:
        lay = LAYOUT.get(name, {})
        lh = lay.get("lh", 32)
        first = lay.get("bar_h", 40) + lay.get("pad", 26)
        # cut only on text-line boundaries so no character is sliced in half
        chunk = int((w * MAX_RATIO - first) // lh) * lh + first
        cuts = list(range(first, h, chunk - first))
        base = os.path.splitext(name)[0]
        for i, top in enumerate(cuts):
            bottom = min(h, top + (chunk - first))
            bottom = first + ((bottom - first) // lh + 1) * lh
            bottom = min(bottom, h)
            out = f"{base}_part{i + 1}.png"
            im.crop((0, top, w, bottom)).save(os.path.join(SHOTS, out))
            pieces.append(out)
    manifest[name] = pieces
    print(name, im.size, "->", len(pieces), "piece(s)")

with open(os.path.join(HERE, "shots", "manifest.json"), "w") as f:
    json.dump(manifest, f, indent=2)
print("manifest written")
