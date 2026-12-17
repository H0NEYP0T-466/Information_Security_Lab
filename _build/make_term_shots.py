#!/usr/bin/env python3
"""
Render captured program output as a REAL terminal screenshot, entirely offscreen.

How it works: the text is loaded into xterm.js — the same terminal emulator engine
VS Code uses — inside a headless Brave instance, so the pixels are produced by a
genuine terminal renderer with a genuine monospace cell grid and ANSI colour
handling. Brave then writes the screenshot to PNG. No window is opened on the
desktop, nothing steals focus.

Usage:
    make_term_shots.py <out.png> <title> <prompt> <lines_file>
"""

import base64
import html
import json
import os
import subprocess
import sys

BUILD = os.path.dirname(os.path.abspath(__file__))
TERM = os.path.join(BUILD, "term")

CELL_W = 7.82      # px per column for DejaVu Sans Mono @ 13px
CELL_H = 16.8      # px per row at lineHeight 1.3
PAD = 10
TITLEBAR = 30
ESC = "\u001b"


def prompt_ansi(user, host, path, cmd):
    return (f"{ESC}[1;32m{user}@{host}{ESC}[0m:{ESC}[1;34m{path}{ESC}[0m"
            f"{ESC}[1;37m${ESC}[0m {cmd}")


def measure(lines, prompt):
    all_lines = [prompt] + lines + [prompt[:prompt.rfind("$") + 1] + " "]
    plain = []
    for line in all_lines:
        # strip ANSI for the width estimate
        out, i = [], 0
        while i < len(line):
            if line[i] == ESC:
                j = line.find("m", i)
                i = len(line) if j == -1 else j + 1
                continue
            out.append(line[i])
            i += 1
        plain.append("".join(out))
    cols = max(60, min(118, max(len(p) for p in plain) + 1))
    rows = len(plain)
    return cols, rows


def build_html(payload, cols, rows, title):
    return f"""<!doctype html>
<html><head><meta charset="utf-8">
<link rel="stylesheet" href="../term/xterm.css">
<style>
  html, body {{ margin:0; padding:0; background:#2b2e33; }}
  #win {{
    width: max-content; background:#232629; border-radius:6px; overflow:hidden;
    box-shadow:0 0 0 1px #15171a; font-family:"DejaVu Sans", sans-serif;
  }}
  #bar {{
    height:{TITLEBAR}px; background:#31363b; display:flex; align-items:center;
    padding:0 10px; position:relative;
  }}
  #title {{ flex:1; text-align:center; color:#eff0f1; font-size:12px; letter-spacing:.2px; }}
  .lights {{ display:flex; gap:7px; }}
  .light {{ width:11px; height:11px; border-radius:50%; }}
  .lx {{ background:#4a4f55; }}
  #termwrap {{ padding:{PAD}px; line-height:0; }}
  .xterm .xterm-viewport {{ background:#232629 !important; overflow:hidden !important; }}
  .xterm-viewport::-webkit-scrollbar, .xterm-screen::-webkit-scrollbar {{ display:none; }}
  .xterm {{ scrollbar-width:none; }}
</style></head>
<body>
<div id="win">
  <div id="bar">
    <div class="lights"><div class="light lx"></div></div>
    <div id="title">{html.escape(title)}</div>
    <div class="lights"><div class="light lx"></div><div class="light lx"></div>
      <div class="light lx"></div></div>
  </div>
  <div id="termwrap"><div id="term"></div></div>
</div>
<script src="../term/xterm.js"></script>
<script>
  const payload = {json.dumps(payload)};
  const term = new Terminal({{
    cols: {cols}, rows: {rows},
    fontFamily: 'DejaVu Sans Mono, monospace',
    fontSize: 13,
    lineHeight: 1.3,
    letterSpacing: 0,
    cursorBlink: false,
    cursorStyle: 'block',
    scrollback: 0,
    theme: {{
      background: '#232629', foreground: '#eff0f1',
      cursor: '#eff0f1',
      black:'#232629', red:'#ed1515', green:'#11d116', yellow:'#f67400',
      blue:'#1d99f3', magenta:'#9b59b6', cyan:'#1abc9c', white:'#eff0f1',
      brightBlack:'#7f8c8d', brightRed:'#c0392b', brightGreen:'#1cdc9a',
      brightYellow:'#fdbc4b', brightBlue:'#3daee9', brightMagenta:'#8e44ad',
      brightCyan:'#16a085', brightWhite:'#ffffff'
    }}
  }});
  term.open(document.getElementById('term'));
  term.write(payload.data);
  window.__ready = true;
</script>
</body></html>"""


def prepare(name, title, prompt_cmd, text):
    """Write shots/<name>.html for a block of console text; return its path."""
    lines = text.rstrip("\n").split("\n")
    prompt = prompt_ansi("fezan", "arch", "~/Univeristy_Data/IS(L)", prompt_cmd)
    tail_prompt = (f"{ESC}[1;32mfezan@arch{ESC}[0m:{ESC}[1;34m~/Univeristy_Data/IS(L){ESC}[0m"
                   f"{ESC}[1;37m${ESC}[0m ")
    data = prompt + "\r\n" + "\r\n".join(lines) + "\r\n" + tail_prompt

    plain = []
    for line in data.replace("\r\n", "\n").split("\n"):
        buf, i = [], 0
        while i < len(line):
            if line[i] == ESC:
                j = line.find("m", i)
                i = len(line) if j == -1 else j + 1
                continue
            buf.append(line[i]); i += 1
        plain.append("".join(buf))
    cols = max(64, min(126, max(len(p) for p in plain) + 2))
    rows = len(plain)
    shots = os.path.join(BUILD, "shots")
    os.makedirs(shots, exist_ok=True)
    page = os.path.join(shots, name + ".html")
    with open(page, "w", encoding="utf-8") as f:
        f.write(build_html({"data": data}, cols, rows, title))
    return page


def main():
    out_png, title, prompt_cmd, lines_file = sys.argv[1:5]
    lines = open(lines_file, encoding="utf-8").read().rstrip("\n").split("\n")
    prompt = prompt_ansi("fezan", "arch", "~/Univeristy_Data/IS(L)", prompt_cmd)
    tail_prompt = (f"{ESC}[1;32mfezan@arch{ESC}[0m:{ESC}[1;34m~/Univeristy_Data/IS(L){ESC}[0m"
                   f"{ESC}[1;37m${ESC}[0m ")
    data = prompt + "\r\n" + "\r\n".join(lines) + "\r\n" + tail_prompt

    # size the grid from the text that will actually be written, not from an estimate
    plain = []
    for line in data.replace("\r\n", "\n").split("\n"):
        buf, i = [], 0
        while i < len(line):
            if line[i] == ESC:
                j = line.find("m", i)
                i = len(line) if j == -1 else j + 1
                continue
            buf.append(line[i]); i += 1
        plain.append("".join(buf))
    cols = max(64, min(126, max(len(p) for p in plain) + 2))
    rows = len(plain)

    shots = os.path.join(BUILD, "shots")
    os.makedirs(shots, exist_ok=True)
    page = os.path.join(shots, os.path.basename(out_png).replace(".png", ".html"))
    with open(page, "w", encoding="utf-8") as f:
        f.write(build_html({"data": data}, cols, rows, title))

    width = int(cols * CELL_W + 2 * PAD + 4)
    height = int(rows * CELL_H + 2 * PAD + TITLEBAR + 6)
    print(json.dumps({"page": page, "width": width, "height": height,
                      "cols": cols, "rows": rows, "png": out_png}))


if __name__ == "__main__":
    main()
