#!/usr/bin/env python3
"""
Convert the generated .docx into a PDF without LibreOffice:
  1. read the .docx with python-docx (paragraphs, runs, embedded images)
  2. emit an A4 print-styled HTML file
  3. print that HTML to PDF with headless Chromium (Brave)

Run with the lab venv:  .venv/bin/python docx_to_pdf.py
"""

import html
import os
import shutil
import subprocess
import sys

from docx import Document
from docx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
DOCX = os.path.join(LAB, "Fall-23-BSCS-466_Week_10_ElGamal.docx")
BUILD = os.path.join(LAB, "_pdf_build")
HTML_OUT = os.path.join(BUILD, "doc.html")
PDF_OUT = os.path.join(LAB, "Fall-23-BSCS-466_Week_10_ElGamal.pdf")

CHROME_CANDIDATES = ["/usr/sbin/brave", "brave", "chromium", "google-chrome-stable"]

os.makedirs(os.path.join(BUILD, "media"), exist_ok=True)


def run_fonts(p):
    """Return the set of font names used by the paragraph."""
    fonts = {r.font.name for r in p.runs if r.font.name}
    return fonts


def has_picture(p):
    return bool(p._p.findall(".//" + qn("w:drawing")))


def png_width(blob):
    """Pixel width of a PNG/JPEG blob (no Pillow in this venv)."""
    if blob[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(blob[16:20], "big")
    if blob[:2] == b"\xff\xd8":
        i = 2
        while i < len(blob) - 9:
            if blob[i] != 0xFF:
                i += 1
                continue
            marker = blob[i + 1]
            seg = int.from_bytes(blob[i + 2:i + 4], "big")
            if marker in (0xC0, 0xC1, 0xC2):
                return int.from_bytes(blob[i + 7:i + 9], "big")
            i += 2 + seg
    return 1000


def picture_targets(doc, p):
    """Resolve the image files referenced by this paragraph."""
    out = []
    for blip in p._p.findall(".//" + qn("a:blip")):
        rid = blip.get(qn("r:embed"))
        if not rid:
            continue
        part = doc.part.related_parts[rid]
        name = os.path.basename(part.partname)
        dest = os.path.join(BUILD, "media", name)
        if not os.path.exists(dest):
            with open(dest, "wb") as f:
                f.write(part.blob)
        out.append(("media/" + name, png_width(part.blob)))
    return out


def is_bold_only(p):
    runs = [r for r in p.runs if r.text.strip()]
    return bool(runs) and all(r.bold for r in runs)


doc = Document(DOCX)
body = []
prev_kind = None

for p in doc.paragraphs:
    text = p.text
    if has_picture(p):
        for src, w in picture_targets(doc, p):
            cls = "logo" if w < 300 else "shot"
            body.append(f'<div class="{cls}"><img src="{src}"></div>')
        prev_kind = "img"
        continue

    if not text.strip():
        if prev_kind != "code":
            body.append('<div class="gap"></div>')
        continue

    fonts = run_fonts(p)
    is_code = fonts == {"Courier New"}
    if is_code:
        if prev_kind != "code":
            body.append("<pre>")
        body.append(html.escape(text))
        prev_kind = "code"
        continue
    else:
        if prev_kind == "code":
            body.append("</pre>")

    centred = p.alignment is not None and "CENTER" in str(p.alignment)
    cls = []
    if centred:
        cls.append("centre")
    if is_bold_only(p):
        cls.append("h2")
    elif p.runs and all(r.italic for r in p.runs if r.text.strip()):
        cls.append("cap")
    body.append('<p class="{}">{}</p>'.format(" ".join(cls), html.escape(text)))
    prev_kind = "p"

if prev_kind == "code":
    body.append("</pre>")

CSS = """
@page { size: A4; margin: 18mm 18mm 16mm 18mm; }
* { box-sizing: border-box; }
body { font-family: "Times New Roman", "Liberation Serif", serif; font-size: 11.5pt;
       line-height: 1.38; color: #000; margin: 0; }
p { margin: 0 0 6pt 0; text-align: justify; }
p.centre { text-align: center; }
p.h2 { font-weight: bold; font-size: 12.5pt; text-align: left; margin: 14pt 0 6pt 0; }
p.cap { font-style: italic; font-size: 9.5pt; text-align: center; margin: 4pt 0 10pt 0; }
pre { font-family: "Courier New", "Liberation Mono", monospace; font-size: 8pt;
      line-height: 1.18; margin: 4pt 0 8pt 0; white-space: pre-wrap;
      word-break: break-word; page-break-inside: auto;
      border: 0.6pt solid #000; background: #F4F4F4; padding: 6pt 7pt; }
.shot { text-align: center; margin: 6pt 0 2pt 0; page-break-inside: avoid; }
.logo { text-align: center; margin: 0 0 4pt 0; }
.logo img { width: 26mm; }
.shot img { width: 150mm; max-width: 150mm; }
.gap { height: 2pt; }
img { page-break-inside: avoid; }
"""

html_doc = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Week 10 - ElGamal</title>
<style>{CSS}</style></head><body>
{chr(10).join(body)}
</body></html>"""

with open(HTML_OUT, "w", encoding="utf-8") as f:
    f.write(html_doc)
print("html:", HTML_OUT, len(html_doc), "chars")

chrome = next((c for c in CHROME_CANDIDATES if shutil.which(c) or os.path.exists(c)), None)
if not chrome:
    sys.exit("no chromium-family browser found")

cmd = [chrome, "--headless", "--disable-gpu", "--no-sandbox",
       "--no-pdf-header-footer", f"--print-to-pdf={PDF_OUT}",
       "file://" + HTML_OUT]
proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
print("chrome exit:", proc.returncode)
if proc.returncode != 0:
    print(proc.stderr[-800:])

if os.path.exists(PDF_OUT):
    print("pdf:", PDF_OUT, os.path.getsize(PDF_OUT), "bytes")
else:
    sys.exit("PDF not produced")
