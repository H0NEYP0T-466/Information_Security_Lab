#!/usr/bin/env python3
"""
Build the Week 10 task document (Word .docx).
Plain student formatting: Times New Roman body, Courier New code, black text only.
Run with the lab venv:  .venv/bin/python build_doc.py
"""

import json
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
OUT = os.path.join(os.path.dirname(HERE), "Fall-23-BSCS-466_Week_10_ElGamal.docx")

doc = Document()

# A4 with one-inch margins
from docx.shared import Cm
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.left_margin = sec.right_margin = Inches(1.0)
sec.top_margin = sec.bottom_margin = Inches(0.9)

# ---- base style -----------------------------------------------------
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")


def para(text="", size=12, bold=False, italic=False, align=None,
         space_before=0, space_after=6, font="Times New Roman"):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    r.font.name = font
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = RGBColor(0, 0, 0)
    return p


def heading(text, size=13):
    return para(text, size=size, bold=True, space_before=12, space_after=6)


def code(path):
    """Insert a source listing as a bordered, shaded monospace block."""
    listing = os.path.join(HERE, "listing", path)
    src = listing if os.path.exists(listing) else os.path.join(HERE, path)
    with open(src, encoding="utf-8") as f:
        lines = f.read().rstrip("\n").split("\n")

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.left_indent = Inches(0.04)
    p.paragraph_format.right_indent = Inches(0.04)

    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "6")
        el.set(qn("w:space"), "4")
        el.set(qn("w:color"), "000000")
        bdr.append(el)
    pPr.append(bdr)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "F4F4F4")
    pPr.append(shd)

    for i, line in enumerate(lines):
        r = p.add_run(line.replace("\t", "    "))
        r.font.name = "Courier New"
        r.font.size = Pt(8)
        r.font.color.rgb = RGBColor(0, 0, 0)
        if i < len(lines) - 1:
            r.add_break()


def picture(path, caption, width_in=6.1):
    """Insert a screenshot from the pre-split manifest (see split_shots.py)."""
    with open(os.path.join(SHOTS, "manifest.json")) as f:
        manifest = json.load(f)
    pieces = manifest.get(path, [path])
    for piece in pieces:
        doc.add_picture(os.path.join(SHOTS, piece), width=Inches(width_in))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    para(caption + ("" if len(pieces) == 1 else f" (shown in {len(pieces)} parts)"),
         size=9.5, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)


# ====================================================================
# Title block
# ====================================================================
logo = os.path.join(HERE, "assets", "lgu-logo.png")
if os.path.exists(logo):
    doc.add_picture(logo, width=Inches(1.0))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

para("Lahore Garrison University", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
para("Department of Computer Science", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
para("Information Security Lab — Week 10 Task", size=14, bold=True,
     align=WD_ALIGN_PARAGRAPH.CENTER, space_before=8, space_after=2)
para("ElGamal Encryption", size=12, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)

info = [
    ("Name", "Muhammad Fezan"),
    ("Roll No", "Fall-23-BSCS-466"),
    ("Section", "L"),
    ("Course", "Information Security Lab — 7th Semester, Fall 2026"),
    ("Submitted to", "Sir Mukkaram Ahmad (Asst. Lect.)"),
]
for k, v in info:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    r1 = p.add_run(f"{k}: ")
    r1.bold = True
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11)
    r2 = p.add_run(v)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(11)

# ====================================================================
# Task 1
# ====================================================================
heading("Task 1: Key Generation and Secure Message Transmission")

para("Bob generates the public parameters p and g, keeps the private key x and publishes "
     "h = g^x mod p. Alice encrypts every character of the tactical message separately using "
     "a fresh random session key k, producing the pair c1 = g^k mod p and c2 = m · h^k mod p, "
     "where m is the ASCII value of the character. Bob rebuilds the shared secret from c1 as "
     "s = c1^x mod p and recovers the character with m = c2 · s⁻¹ mod p, where s⁻¹ is the "
     "modular multiplicative inverse of s modulo p.")

para("The group used is a 64-bit safe prime, p = 9942187518320037287 with p = 2q + 1, and "
     "g = 5 is a generator of the group. Both are hardcoded because they are public values; "
     "the private key x is generated at run time.", space_after=8)

para("Source code (task1_elgamal.py):", italic=True, space_after=2)
code("task1_elgamal.py")

para("Console output:", italic=True, space_before=6, space_after=2)
picture("shot_task1.png", "Figure 1: Key generation, per-character encryption, successful decryption and the prototype bug.")

para("The decryption returns the original string exactly, which confirms that the modular "
     "inverse of the shared secret recovers every character. The last part of the output shows "
     "the fault in the prototype: when c2 is not reduced modulo p, a repeated character produces "
     "an identical ciphertext value every time, so the ciphertext leaks the repetition pattern "
     "of the plaintext.")

# ====================================================================
# Task 2
# ====================================================================
heading("Task 2: Cryptanalysis — Exploiting Reuse of the Ephemeral Key k")

para("Two messages m1 and m2 are encrypted with the same session key k. The attacker sees:", space_after=4)
para("C1 = ( c1 , c2a ) = ( g^k mod p ,  m1 · h^k mod p )", size=11.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
para("C2 = ( c1 , c2b ) = ( g^k mod p ,  m2 · h^k mod p )", size=11.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)

para("Both ciphertexts carry the same first component c1, which is itself the evidence that k was "
     "reused. The secret factor h^k is identical in the two second components, so dividing them "
     "cancels it out:", space_after=4)
para("c2b · c2a⁻¹  ≡  (m2 · h^k) · (m1 · h^k)⁻¹  ≡  m2 · m1⁻¹   (mod p)",
     size=11.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
para("Multiplying both sides by m1 gives the unknown message directly:", space_after=4)
para("m2  ≡  c2b · m1 · c2a⁻¹   (mod p)", size=11.5, bold=True,
     align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

para("The private key x never appears in this expression, so the attacker recovers m2 from public "
     "data alone, provided at least one of the two plaintexts is known. The exploit below encrypts "
     "\"ATTACK AT DAWN\" and \"RETREAT 0600HR\" with the developer's hardcoded k and recovers the "
     "second message character by character.", space_after=8)

para("Source code (task2_k_reuse_attack.py):", italic=True, space_after=2)
code("task2_k_reuse_attack.py")

para("Console output:", italic=True, space_before=6, space_after=2)
picture("shot_task2.png", "Figure 2: The same c1 appears for both messages, and the second plaintext is recovered without x.")

para("The recovered string matches the original message exactly. The important observation is that "
     "cracking a single message is not required: one reused k exposes every message encrypted with it.")

# ====================================================================
# Task 3
# ====================================================================
heading("Task 3: Non-Determinism — a Fresh k for Every Encryption")

para("The implementation is changed so that k is drawn from the operating system's cryptographic "
     "random source (the secrets module) for every single character, in the range 1 ≤ k ≤ q−1. "
     "The same plaintext \"ATTACK AT DAWN\" is then encrypted twice with the same public key.", space_after=8)

para("Source code (task3_random_k.py):", italic=True, space_after=2)
code("task3_random_k.py")

para("Console output:", italic=True, space_before=6, space_after=2)
picture("shot_task3.png", "Figure 3: Two encryptions of the same plaintext under the same public key.")

para("The two ciphertexts share no single component: zero identical c1 values and zero identical c2 "
     "values across the fourteen characters, and both decrypt back to the same plaintext. The reason "
     "is that c1 = g^k changes with every new k, and the shared secret h^k changes with it, so c2 is "
     "different even when m is the same. An attacker who compares two ciphertexts therefore learns "
     "nothing about whether the underlying messages are equal, and the probability of two encryptions "
     "accidentally choosing the same k is about 2⁻⁶² for this 64-bit prime.")

doc.save(OUT)
print("saved:", OUT)
