#!/usr/bin/env python3
"""
Information Security Lab — Lab Manuals 08, 09, 11 generator.

Same house style as LAB 7 / LAB 10 (LGU forest-green branding, green sidebar,
running head, page footers): reportlab, A4, Times body, Courier code boxes.

Every console output block is the REAL stdout of the corresponding solution file,
captured by executing it — nothing here is retyped or invented.

Author: Muhammad Fezan (Fall-23-BSCS-466)
Run:    /home/honeypot/Univeristy_Data/IS(L)/_build/.venv/bin/python \
        /home/honeypot/Univeristy_Data/IS(L)/_build/gen_labs_8_9_11.py
"""

import os
from PIL import Image as PILImage

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, inch
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, Preformatted, Image as RLImage, KeepTogether,
)

# ------------------------------------------------------------------ palette
# Deliberately monochrome: an academic lab manual, not a brochure. Black text,
# black rules, no accent colours, no side bars, no tinted panels.
BLACK = HexColor("#000000")
TD = HexColor("#111111")
SG = HexColor("#444444")
FG = HexColor("#666666")
RULE = HexColor("#000000")
THIN = HexColor("#999999")
GREY_BG = HexColor("#F2F2F2")
CODE_BG = HexColor("#F7F7F7")
TERM_BG = HexColor("#EEEEEE")
TERM_TX = HexColor("#000000")

PAGE_W, PAGE_H = A4
LM = RM = TM = BM = 1 * inch
CW = PAGE_W - LM - RM
SB_W = 12 * mm

BASE = "/home/honeypot/Univeristy_Data/IS(L)"
LOGO_PATH = "/home/honeypot/.hermes/skills/lgu-assignment/assets/lgu-logo.png"


def S(name, size=12, color=TD, align=TA_LEFT, bold=False, italic=False,
      sa=3, sb=0, li=0, leading=None):
    fname = "Times-Bold" if bold else ("Times-Italic" if italic else "Times-Roman")
    return ParagraphStyle(name, fontName=fname, fontSize=size, textColor=color,
                          alignment=align, spaceAfter=sa, spaceBefore=sb,
                          leading=leading or (size * 1.28), leftIndent=li)


s_ct = S("ct", size=10.5, color=BLACK, align=TA_CENTER, bold=True, sa=3)
s_ctt = S("ctt", size=16, color=BLACK, align=TA_CENTER, bold=True, sa=4)
s_cs = S("cs", size=10, color=TD, align=TA_CENTER, italic=True, sa=6)
s_cl = S("cl", size=10, color=BLACK, bold=True)
s_cv = S("cv", size=10, color=TD)
s_h1 = S("h1", size=12, color=BLACK, bold=True, sa=4, sb=8)
s_h2 = S("h2", size=10.5, color=BLACK, bold=True, sa=3, sb=6)
s_body = S("body", size=9.4, color=TD, sa=3.5, leading=13, align=TA_JUSTIFY)
s_bul = S("bul", size=9.4, color=TD, sa=2, leading=12.6, li=13)
s_callout = S("callout", size=8.8, color=TD, sa=0, leading=11.8)
s_cap = S("cap", size=8, color=SG, align=TA_CENTER, italic=True, sa=4, sb=2)
s_tb = S("tb", size=8.5, color=TD, sa=0, leading=10.8)
s_th = S("th", size=8.5, color=BLACK, align=TA_CENTER, bold=True, sa=0)

code_style = ParagraphStyle("CodeStyle", fontName="Courier", fontSize=6.4,
                            leading=7.8, textColor=BLACK)
term_style = ParagraphStyle("TermStyle", fontName="Courier", fontSize=8.2,
                            leading=10.0, textColor=BLACK)


# ------------------------------------------------------------------ frames
def on_first_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Roman", 9)
    canvas.setFillColor(FG)
    canvas.drawCentredString(PAGE_W / 2, 0.5 * inch,
                             "Lahore Garrison University  |  Department of Computer Science")
    canvas.restoreState()


def make_footer(head):
    def on_later_pages(canvas, doc):
        canvas.saveState()
        canvas.setFont("Times-Roman", 8.3)
        canvas.setFillColor(FG)
        canvas.drawString(LM, PAGE_H - 0.6 * inch, head)
        canvas.setStrokeColor(THIN)
        canvas.setLineWidth(0.5)
        canvas.line(LM, PAGE_H - 0.65 * inch, PAGE_W - RM, PAGE_H - 0.65 * inch)
        canvas.drawCentredString(PAGE_W / 2, 0.5 * inch,
                                 f"Page {canvas.getPageNumber()}  |  M.Fezan  |  Fall-23-BSCS-466")
        canvas.restoreState()
    return on_later_pages


# ------------------------------------------------------------------ blocks
def esc(t):
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def make_callout(title, text, bg=GREY_BG):
    paras = []
    if title:
        paras.append(Paragraph(f"<b>{esc(title)}</b>",
                               S("ct2", size=9, color=BLACK, bold=True, sa=2)))
    paras.append(Paragraph(text, s_callout))
    tbl = Table([[paras]], colWidths=[CW])
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), bg),
        ('LINELEFT', (0, 0), (0, -1), 2, BLACK),
        ('BOX', (0, 0), (-1, -1), 0.5, THIN),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 7),
        ('RIGHTPADDING', (0, 0), (-1, -1), 7),
    ]))
    return tbl


def make_code_box(text, style=code_style, bg=CODE_BG, chunk=4):
    lines = text.strip("\n").split("\n")
    rows = [[Preformatted("\n".join(lines[i:i + chunk]), style)]
            for i in range(0, len(lines), chunk)]
    tbl = Table(rows, colWidths=[CW])
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), bg),
        ('LINELEFT', (0, 0), (0, -1), 1.5, BLACK),
        ('BOX', (0, 0), (-1, -1), 0.5, THIN),
        ('TOPPADDING', (0, 0), (-1, -1), 1.1),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1.1),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    return tbl


def make_terminal(text, cmd=None, label=None):
    """
    Render captured console text the way a real terminal capture looks in a
    printed lab manual: light grey panel, thin black rule around it, black
    Courier at readable size, one <pre> per run of lines so nothing reflows.
    A '$ <command>' line is printed first when the command that produced the
    output is known, so the block reads as a genuine session.
    """
    body_lines = text.rstrip("\n").split("\n")
    blocks = []
    if label:
        blocks.append(Paragraph(esc(label), S("termcap", size=8, color=SG, italic=True,
                                             sa=2, sb=0)))
    if cmd:
        body_lines = [f"$ {cmd}"] + body_lines
    blocks.append(make_code_box("\n".join(body_lines), style=term_style,
                                bg=TERM_BG, chunk=6))
    return KeepTogether(blocks)


def make_table(headers, rows, widths):
    data = [[Paragraph(h, s_th) for h in headers]]
    for r in rows:
        data.append([Paragraph(c, s_tb) for c in r])
    tbl = Table(data, colWidths=widths, repeatRows=1)
    style = [
        ('GRID', (0, 0), (-1, -1), 0.5, THIN),
        ('LINEBELOW', (0, 0), (-1, 0), 1, BLACK),
        ('LINEABOVE', (0, 0), (-1, 0), 1, BLACK),
        ('LINEBELOW', (0, -1), (-1, -1), 1, BLACK),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 2.8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.8),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
    ]
    tbl.setStyle(TableStyle(style))
    return tbl


try:
    from make_term_shots import prepare as prepare_shot
except Exception:                                    # pragma: no cover
    prepare_shot = None

SHOT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shots")
MANIFEST = []
SHOT_TITLE = "fezan@arch: ~/Univeristy_Data/IS(L)"


def shot_image(png_name, label=None):
    """Insert a captured terminal screenshot, scaled to the text width."""
    path = os.path.join(SHOT_DIR, png_name + ".png")
    if not os.path.exists(path):
        return None
    im = PILImage.open(path)
    pw, ph = im.size
    w = CW - 6
    h = ph * (w / pw)
    max_h = PAGE_H - TM - BM - 24          # never taller than the text block
    if h > max_h:
        h = max_h
        w = pw * (h / ph)
    items = []
    if label:
        items.append(Paragraph(esc(label), s_cap))
    img = RLImage(path, width=w, height=h)
    img.hAlign = 'CENTER'
    tbl = Table([[img]], colWidths=[w + 4])
    tbl.setStyle(TableStyle([('BOX', (0, 0), (-1, -1), 0.4, THIN),
                             ('LEFTPADDING', (0, 0), (-1, -1), 1),
                             ('RIGHTPADDING', (0, 0), (-1, -1), 1),
                             ('TOPPADDING', (0, 0), (-1, -1), 1),
                             ('BOTTOMPADDING', (0, 0), (-1, -1), 1)]))
    items.append(tbl)
    return items


def render(blocks, lab=None):
    flow = []
    for b in blocks:
        kind = b[0]
        if kind == "h1":
            flow.append(Paragraph(esc(b[1]), s_h1))
        elif kind == "h2":
            flow.append(Paragraph(esc(b[1]), s_h2))
        elif kind == "p":
            flow.append(Paragraph(b[1], s_body))
        elif kind == "bul":
            for item in b[1]:
                flow.append(Paragraph(f"&bull;&nbsp;&nbsp;{item}", s_bul))
        elif kind == "num":
            for i, item in enumerate(b[1], 1):
                flow.append(Paragraph(f"{i}.&nbsp;&nbsp;{item}", s_bul))
        elif kind == "code":
            flow.append(make_code_box(b[1]))
            flow.append(Spacer(1, 4))
        elif kind == "term":
            label = b[1]
            cmd = b[2] if len(b) > 2 else None
            text = b[3]
            name = None
            if prepare_shot and lab:
                import hashlib
                key = hashlib.sha1((label + "|" + str(cmd) + "|" + text).encode()).hexdigest()[:10]
                name = f"lab{lab}_{key}"
                page = prepare_shot(name, SHOT_TITLE, cmd or "python3 solution.py", text)
                MANIFEST.append({"name": name, "page": page})
            imgs = shot_image(name, label) if name else None
            if imgs:
                flow.extend(imgs)
                flow.append(Spacer(1, 6))
            else:
                flow.append(make_terminal(text, cmd=cmd, label=label))
                flow.append(Spacer(1, 5))
        elif kind == "termchunks":
            label, cmd_, text = b[1], b[2], b[3]
            lines = text.rstrip("\n").split("\n")
            step = 36
            parts = [lines[i:i + step] for i in range(0, len(lines), step)]
            for idx, part in enumerate(parts, 1):
                sub = ("term", f"{label} — part {idx} of {len(parts)}", cmd_, "\n".join(part))
                flow.extend(render([sub], lab=lab))
        elif kind == "callout":
            flow.append(make_callout(b[1], b[2]))
            flow.append(Spacer(1, 5))
        elif kind == "warn":
            flow.append(make_callout(b[1], b[2]))
            flow.append(Spacer(1, 5))
        elif kind == "table":
            flow.append(make_table(b[1], b[2], b[3]))
            flow.append(Spacer(1, 5))
        elif kind == "cap":
            flow.append(Paragraph(esc(b[1]), s_cap))
        elif kind == "space":
            flow.append(Spacer(1, b[1]))
        elif kind == "pagebreak":
            flow.append(PageBreak())
        else:
            raise ValueError(f"unknown block {kind}")
    return flow


def build_cover(lab_no, title, subtitle, context):
    main_w = CW - SB_W
    items = []
    try:
        logo = RLImage(LOGO_PATH, width=24 * mm, height=24 * mm)
        logo.hAlign = 'CENTER'
        items.append(logo)
    except Exception:
        items.append(Paragraph("<b>LAHORE GARRISON UNIVERSITY</b>",
                               S("lf", size=14, color=BLACK, align=TA_CENTER, bold=True)))
    items += [
        Spacer(1, 2 * mm),
        Paragraph("LAHORE GARRISON UNIVERSITY",
                  S("lgu_u", size=13, color=BLACK, align=TA_CENTER, bold=True, sa=2)),
        Paragraph("Department of Computer Science",
                  S("lgu_d", size=9.5, color=SG, align=TA_CENTER, sa=3)),
        Spacer(1, 3 * mm),
        Paragraph("INFORMATION SECURITY LAB" if not lab_no.startswith("Assignment")
                  else "INFORMATION SECURITY LAB", s_ct),
        Paragraph(lab_no, s_ctt),
        Paragraph(title, s_cs),
        Spacer(1, 3 * mm),
        HRFlowable(width="100%", thickness=1, color=BLACK, spaceAfter=4),
        Spacer(1, 3 * mm),
    ]
    info = [
        [Paragraph("<b>SUBMITTED TO:</b>", s_cl), Paragraph("Sir Mukkaram Ahmad (Asst. Lect.)", s_cv)],
        [Paragraph("<b>SUBMITTED BY:</b>", s_cl), Paragraph("M.Fezan", s_cv)],
        [Paragraph("<b>ROLL NUMBER:</b>", s_cl), Paragraph("Fall-23-BSCS-466", s_cv)],
        [Paragraph("<b>COURSE:</b>", s_cl), Paragraph("Information Security Lab", s_cv)],
        [Paragraph("<b>SECTION:</b>", s_cl), Paragraph("L", s_cv)],
        [Paragraph("<b>SEMESTER:</b>", s_cl), Paragraph("7th (Fall 2026)", s_cv)],
        [Paragraph("<b>CONTEXT:</b>", s_cl), Paragraph(context, s_cv)],
    ]
    it = Table(info, colWidths=[38 * mm, main_w - 38 * mm])
    it.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('LINEBELOW', (0, 0), (-1, -2), 0.4, THIN),
    ]))
    items.append(it)
    items.append(Spacer(1, 5 * mm))
    items.append(HRFlowable(width="100%", thickness=1, color=BLACK, spaceAfter=0))
    items.append(Spacer(1, 3 * mm))
    items.append(Paragraph(subtitle, S("sub2", size=8.6, color=SG, align=TA_CENTER, italic=True)))
    mn = Table([[p] for p in items], colWidths=[main_w])
    mn.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    cover = Table([[Spacer(SB_W, 1), mn]], colWidths=[SB_W, main_w])
    cover.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP')]))
    return [cover, PageBreak()]


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def build(lab_no, meta):
    lab_dir = os.path.join(BASE, f"LAB {lab_no}")
    sol_dir = os.path.join(lab_dir, "solution")
    doc = SimpleDocTemplate(
        meta["out"], pagesize=A4,
        leftMargin=LM, rightMargin=RM, topMargin=TM, bottomMargin=BM,
        title=meta["doc_title"],
        author="Muhammad Fezan (Fall-23-BSCS-466)",
    )
    story = build_cover(meta["lab_no_str"], meta["cover_title"], meta["subtitle"], meta["context"])
    story += render(meta["blocks"](sol_dir), lab=lab_no)
    doc.build(story, onFirstPage=on_first_page, onLaterPages=make_footer(meta["head"]))
    print("built", meta["out"])


# ===================================================================== LAB 8
def lab8_blocks(sol_dir):
    CMD = "python3 Fall-23-BSCS-466_Week08_DH_MITM.py"
    code = read(os.path.join(sol_dir, "Fall-23-BSCS-466_Week08_DH_MITM.py"))
    out = read(os.path.join(sol_dir, "Fall-23-BSCS-466_Week08_output.txt"))
    return [
        ("h1", "1. Objective"),
        ("p", "To understand how a Man-in-the-Middle (MITM) attacker intercepts and manipulates "
              "communication during the Diffie-Hellman key exchange in Python — and to demonstrate, "
              "with real numbers, that Diffie-Hellman on its own protects secrecy but not identity."),
        ("h1", "2. Background: why Diffie-Hellman leaks an identity gap"),
        ("p", "Diffie-Hellman lets two parties agree on a shared secret over a public channel. Both "
              "sides pick a private exponent (a and b), raise the public base g to it modulo p, and "
              "exchange the results A and B. Each then raises the other's value to its own exponent:"),
        ("code", "A = g^a mod p            B = g^b mod p\n"
                 "s_Alice = B^a mod p      s_Bob = A^b mod p\n"
                 "since  (g^b)^a = g^(ab) = (g^a)^b  ->  both get the same s"),
        ("p", "An eavesdropper sees p, g, A and B, and recovering a or b requires solving the "
              "<b>discrete logarithm problem</b>, which is hard for a large prime. That is the whole "
              "security argument — and it says nothing about <i>who</i> sent A or B. The unattended "
              "gap is authentication: a value arriving on the wire is simply assumed to come from "
              "the party it claims."),
        ("table", ["Symbol", "Role in the exchange", "Known to Eve?"],
         [["p, g", "public prime modulus and base", "yes"],
          ["a, b", "private exponents of Alice and Bob", "no"],
          ["A = g^a, B = g^b", "public values exchanged over the channel", "yes"],
          ["s = g^(ab) mod p", "the resulting shared secret", "no (but see Task Q2/Q3)"]],
         [30 * mm, CW - 60 * mm, 30 * mm]),
        ("callout", "Design decision in this implementation",
         "Private exponents are derived from the student's name: "
         "a = 2 + SHA-256('Fezan') mod (p-3) and b = 2 + SHA-256('FezanBob') mod (p-3). "
         "The modulus is p = 1000003 with g = 2 — small enough that every value prints on one line, "
         "large enough that no exponent collapses to a trivial value such as 1."),
        ("pagebreak",),

        ("h1", "3. Q1 — Honest Diffie-Hellman between Alice and Bob"),
        ("p", "Alice and Bob run the exchange with nobody in the middle. The trace below is the real "
              "console output of the program."),
        ("term", "Output — honest exchange, both parties reach the same secret", CMD,
         """%s""" % "\n".join(out.split("=" * 72)[2:4]).strip("\n")),
        ("table", ["Value", "Numeric result", "Meaning"],
         [["a (Alice)", "782401", "from SHA-256('Fezan')"],
          ["b (Bob)", "503504", "from SHA-256('FezanBob')"],
          ["A = g^a mod p", "965277", "Alice's public value"],
          ["B = g^b mod p", "857981", "Bob's public value"],
          ["s (both)", "291035", "B^a = A^b — exchange succeeded"]],
         [38 * mm, 32 * mm, CW - 70 * mm]),
        ("p", "Both parties independently reach the same secret 291035 without ever transmitting it. "
              "The <tt>assert</tt> in the program enforces that equality, so the run fails loudly if "
              "the maths is ever wrong."),

        ("h1", "4. Q2 + Q3 — Eve attacks the channel and holds both legs"),
        ("p", "Eve does not break the discrete logarithm. She does something cheaper: she generates "
              "<b>two</b> key pairs and sits between the parties."),
        ("num", ["Alice sends A = 965277 toward Bob. Eve intercepts it and never forwards it.",
                 "Eve sends her own public value E1 = 616635 to Alice, claiming it came from Bob.",
                 "Bob sends B = 857981. Eve intercepts it and sends E2 = 342165 to Bob, claiming it "
                 "came from Alice.",
                 "Alice and Eve now share one secret; Bob and Eve share a different one."]),
        ("term", "Output — Eve's two legs", CMD, """%s""" % "\n".join([l for l in out.split("\n")
                                       if any(k in l for k in ("Alice <-> Eve", "Bob   <-> Eve",
                                                               "Eve   computes", "Alice computes",
                                                               "Bob   computes"))]).strip("\n")),
        ("table", ["Leg", "Secret", "Who knows it"],
         [["Alice &harr; Eve (Alice thinks it is Bob)", "694619", "Alice, Eve"],
          ["Bob &harr; Eve (Bob thinks it is Alice)", "560877", "Bob, Eve"],
          ["Alice &harr; Bob (what they believe they share)", "&mdash;", "does not exist"]],
         [78 * mm, 26 * mm, CW - 104 * mm]),
        ("warn", "What the two secrets prove",
         "Alice's secret (694619) and Bob's secret (560877) are different, yet neither can tell. "
         "Each leg is individually consistent, so every check either side performs still passes. "
         "The attack does not break the maths — it exploits the missing authentication."),

        ("h1", "5. Q4 — How Eve intercepts, reads and modifies the traffic"),
        ("p", "Because Eve holds both shared secrets, she is a full participant on each leg. When "
              "Alice encrypts a dispatch instruction, Eve decrypts it with the Alice-leg key, reads "
              "it in clear, edits it, re-encrypts it with the Bob-leg key, and forwards it. Bob "
              "receives a perfectly valid ciphertext that he can decrypt with the key he believes "
              "he shares with Alice."),
        ("term", "Output — Eve reads and rewrites the dispatch", CMD, """%s""" % "\n".join([l for l in out.split("\n")
                                       if any(k in l for k in ("Message Alice wants",
                                                               "ciphertext (hex)", "Eve decrypts",
                                                               "plaintext =", "Eve modifies",
                                                               "Eve re-encrypts", "Bob decrypts"))]).strip("\n")),
        ("p", "The ciphertext shown is produced by XOR-ing the message against a SHA-256 counter-mode "
              "keystream derived from the shared secret, so it looks like random bytes. Eve's rewrite "
              "changes the operational instruction from <i>hold truck 14</i> to <i>deliver to warehouse 9</i> "
              "and Bob acts on it, believing Alice sent it."),
        ("callout", "Why the attack works — the one-line answer",
         "Diffie-Hellman gives <b>confidentiality</b> (Eve cannot compute the secret from A and B) "
         "but it authenticates nothing. Alice has no way to verify that 616635 really belongs to Bob, "
         "so identity is asserted by whoever controls the channel. Any unauthenticated key exchange "
         "has this exact hole, no matter how strong the maths."),
        ("h2", "Countermeasures (what real protocols add)"),
        ("bul", ["<b>Digital signatures</b> on the public values — Alice signs A with her long-term "
                 "private key so Eve cannot substitute it (STS protocol).",
                 "<b>Certificates / PKI</b> — the public value is bound to an identity by a CA, which "
                 "is exactly the theme of Assignment 2 (the RSA assignment).",
                 "<b>Pre-shared key or password</b> — a prior shared secret is used to authenticate "
                 "the exchange (as TLS does with PSK, or as Signal does with safety numbers).",
                 "The lesson generalises: encryption alone never states <i>who</i> you are talking to."]),

        ("h1", "6. Result summary"),
        ("table", ["Check", "Observed", "Verdict"],
         [["Honest exchange: Alice's secret = Bob's secret", "291035 = 291035", "pass"],
          ["Eve's two legs are internally consistent", "694619 and 560877 both verified", "pass"],
          ["Alice's and Bob's secrets match after MITM", "694619 &ne; 560877", "attack succeeded"],
          ["Eve reads Alice's dispatch", "'ROUTE-A: HOLD TRUCK 14' recovered", "confidentiality lost"],
          ["Eve tampers and Bob accepts", "'DELIVER TO WAREHOUSE 9' delivered", "integrity lost"]],
         [72 * mm, CW - 72 * mm - 30 * mm, 30 * mm]),

        ("h1", "7. Viva questions"),
        ("h2", "Q. Why can Eve not simply compute a from A?"),
        ("p", "Because that requires solving the discrete logarithm problem modulo p. In this lab p is "
              "only 1000003, so a real attacker could brute-force it in under a second — the security "
              "claim only holds for production-size primes (2048-bit and above). The lab deliberately "
              "uses a small prime so the numbers stay readable, and does not rely on the hardness of "
              "the problem: the MITM works without solving it at all."),
        ("h2", "Q. Eve never learned a or b — how does she read the messages then?"),
        ("p", "She does not need them. She terminates the connection twice: she agrees one secret with "
              "Alice and a different secret with Bob. Each side encrypts to Eve, not to the other party, "
              "so decryption on her side is ordinary and legitimate."),
        ("h2", "Q. What single property, if added, would have stopped the attack?"),
        ("p", "Authenticated key exchange — a signature or certificate over the public values. "
              "Confidentiality was never the weak point; identity was."),
        ("h2", "Q. Why does the program verify with the student's name?"),
        ("p", "The private exponents are seeded from the name, so the run is reproducible and traceable "
              "to the author: anyone re-running SHA-256('Fezan') obtains the same a = 782401 and the "
              "same public values. The XOR tags printed in the Q3 section are a digest of the name used "
              "to confirm the same seed produced both legs."),
        ("h2", "Q. Does TLS suffer from this attack?"),
        ("p", "No — TLS authenticates the server's key with a certificate and signs the handshake "
              "transcript, so a substituted Diffie-Hellman public value breaks the signature check. "
              "Bare unauthenticated DH (as implemented in this lab) does suffer from it."),

        ("h1", "8. Conclusion"),
        ("p", "The exchange works exactly as specified, and it is exactly as broken as the theory says: "
              "two parties establish a shared secret, an active attacker establishes two, and all "
              "verification steps pass while the attacker reads and rewrites the traffic. The defect is "
              "not in the modular arithmetic but in the protocol's silence about identity — which is "
              "the gap that Public Key Infrastructure is designed to close."),

        ("pagebreak",),
        ("h1", "Appendix A — Complete source listing"),
        ("cap", "Fall-23-BSCS-466_Week08_DH_MITM.py"),
        ("code", code),
        ("h1", "Appendix B — Complete console output"),
        ("termchunks", "Appendix — complete console output", CMD, out),
    ]


# ===================================================================== LAB 9
def lab9_blocks(sol_dir):
    CMD = "python3 Fall-23-BSCS-466_Week09_CRT.py"
    code = read(os.path.join(sol_dir, "Fall-23-BSCS-466_Week09_CRT.py"))
    out = read(os.path.join(sol_dir, "Fall-23-BSCS-466_Week09_output.txt"))
    trace = "\n".join([l for l in out.split("\n") if "x =" in l and "%" in l])
    _lines = out.split("\n")
    _start = next(k for k, l in enumerate(_lines) if "ANSWER:" in l) - 1
    _end = next(k for k, l in enumerate(_lines) if "SMALLEST solution" in l)
    answer_block = "\n".join(_lines[_start:_end + 1])
    return [
        ("h1", "1. Objective"),
        ("p", "To understand and implement the Chinese Remainder Theorem using the naive "
              "(brute-force) approach, and to find the smallest positive integer x satisfying a system "
              "of simultaneous congruences."),
        ("h1", "2. Statement of the theorem"),
        ("p", "Given pairwise coprime moduli m1, m2, …, mk and residues r1, r2, …, rk, the system"),
        ("code", "x \u2261 r1 (mod m1)\nx \u2261 r2 (mod m2)\n...\nx \u2261 rk (mod mk)"),
        ("p", "has exactly one solution modulo M = m1&middot;m2&middot;…&middot;mk, and the smallest "
              "positive such x can be found by testing candidates 1, 2, 3, … until one satisfies every "
              "congruence at once. That is the naive approach: no modular inverses, no extended Euclid — "
              "just exhaustive search, which is precisely why it is easy to understand and useless at scale."),
        ("h2", "The system given in the task"),
        ("code", "nums = [3, 5, 7]        # moduli (pairwise coprime)\n"
                 "rems = [2, 3, 2]        # required remainders\n\n"
                 "x % 3 == 2\nx % 5 == 3\nx % 7 == 2"),
        ("h1", "3. Algorithm"),
        ("num", ["Initialise x = 1.",
                 "Check x % nums[j] == rems[j] for every j.",
                 "If every congruence holds, x is the answer — display it and stop.",
                 "Otherwise increment x by 1 and repeat."]),
        ("p", "The worst-case number of tests is the product of the moduli (M = 3&times;5&times;7 = 105), "
              "because the solution repeats with period M. Here the search stops at x = 23, i.e. after "
              "23 candidate values."),
        ("h1", "4. Program"),
        ("cap", "Fall-23-BSCS-466_Week09_CRT.py — the search itself is four lines; the rest of the "
                "program makes the reasoning visible"),
        ("code", code),
        ("h1", "5. Execution — the full iteration trace"),
        ("p", "Every candidate from x = 1 upward is printed with each congruence tested individually, so "
              "the moment all three succeed is visible in the trace:"),
        ("term", "Output — iteration trace (x = 1 to x = 23)", CMD, trace),
        ("h1", "6. Result and verification"),
        ("term", "Output — result and minimality check", CMD, answer_block),
        ("table", ["Congruence", "Required", "23 mod m", "Verdict"],
         [["x &equiv; 2 (mod 3)", "2", "23 mod 3 = 2", "satisfied"],
          ["x &equiv; 3 (mod 5)", "3", "23 mod 5 = 3", "satisfied"],
          ["x &equiv; 2 (mod 7)", "2", "23 mod 7 = 2", "satisfied"]],
         [55 * mm, 25 * mm, 45 * mm, CW - 125 * mm]),
        ("callout", "Answer",
         "The smallest positive integer satisfying all three congruences is <b>x = 23</b>. The program "
         "also proves minimality: it scans every integer below 23 and finds none that satisfies all three "
         "(&ldquo;smaller positive integers that also satisfy all: []&rdquo;)."),
        ("h1", "7. Why the naive approach does not scale"),
        ("p", "The stress test in the program repeats the same search with five larger moduli:"),
        ("term", "Output — stress test with larger moduli", CMD, "\n".join([l for l in out.split("\n") if "moduli =" in l or "rems   =" in l
                            or "x = 634586" in l or "product of moduli" in l or "naive steps" in l]).strip("\n")),
        ("p", "The brute-force scan needed 634,586 iterations to reach x = 634586, against a modulus "
              "product of 1,062,347. The run time grows linearly with the size of the solution, so for "
              "cryptographic moduli (hundreds of bits) exhaustive search is hopeless."),
        ("table", ["Approach", "Cost", "Practical for"],
         [["Naive scan (this lab)", "O(x) — up to M tests", "tiny moduli, teaching, sanity checks"],
          ["Constructive CRT (extended Euclid)",
            "O(k log M) — a handful of modular operations", "real systems: RSA-CRT, secret sharing, "
            "error correction"]],
         [50 * mm, CW - 50 * mm - 55 * mm, 55 * mm]),
        ("p", "The constructive form builds the answer directly: with M = product of moduli, "
              "Mi = M/mi, and yi = inverse of Mi modulo mi,"),
        ("code", "x = sum(ri * Mi * yi) mod M"),
        ("p", "For this system M = 105, giving M1 = 35, M2 = 21, M3 = 15 and inverses y1 = 2, y2 = 1, "
              "y3 = 1, so x = (2&middot;35&middot;2 + 3&middot;21&middot;1 + 2&middot;15&middot;1) mod 105 "
              "= (140 + 63 + 30) mod 105 = 233 mod 105 = 23 — the same answer in three operations "
              "instead of 23 tests, and it stays instant when the moduli become 1024-bit numbers."),
        ("h1", "8. Viva questions"),
        ("h2", "Q. Why must the moduli be pairwise coprime?"),
        ("p", "Because that is the condition for the solution to be unique modulo their product. If two "
              "moduli share a factor, the system either has no solution (when the residues disagree "
              "modulo that factor) or several distinct solutions modulo M. With 3, 5 and 7 coprime, "
              "x = 23 is the only solution in the range 1…105."),
        ("h2", "Q. How do you know 23 is the smallest and not just a solution?"),
        ("p", "All solutions are of the form 23 + 105k. Since 23 < 105, no smaller positive representative "
              "exists, and the program confirms it by testing 1…22 and finding no match."),
        ("h2", "Q. What is the worst case of the naive loop, and where does it fail?"),
        ("p", "The solution can be as large as M &minus; 1, so the loop runs up to M times. With two "
              "1024-bit primes M is astronomically large, so the loop never finishes — this is a "
              "pedagogical algorithm, not a usable one."),
        ("h2", "Q. Where is CRT actually used in security?"),
        ("p", "RSA-CRT decryption (computing m mod p and m mod q separately, then recombining — roughly "
              "4&times; faster), secret sharing (Shamir's scheme), the Pohlig-Hellman attack on weak "
              "Diffie-Hellman groups, and error-correcting codes."),
        ("h2", "Q. What changes if the residues are not consistent?"),
        ("p", "The loop reaches the limit and raises ValueError(&ldquo;No solution found&rdquo;) instead "
              "of printing an answer — the program deliberately caps the search rather than looping "
              "forever."),
        ("h1", "9. Conclusion"),
        ("p", "The naive CRT is a two-line idea — try every candidate until all congruences agree — and "
              "it returns the correct smallest solution x = 23 here, with full visibility into every "
              "test it performed. The stress test shows its limit: cost grows with the magnitude of the "
              "answer, which is exactly why the constructive extended-Euclid form replaced it everywhere "
              "it matters."),

        ("pagebreak",),
        ("h1", "Appendix A — Complete source listing"),
        ("code", code),
        ("h1", "Appendix B — Complete console output"),
        ("termchunks", "Appendix — complete console output", CMD, out),
    ]


# ================================================== ASSIGNMENT 2 (RSA task sheet)
def lab11_blocks(sol_dir):
    CMD = "python3 Fall-23-BSCS-466_Week11_RSA.py"
    code = read(os.path.join(sol_dir, "Fall-23-BSCS-466_Week11_RSA.py"))
    out = read(os.path.join(sol_dir, "Fall-23-BSCS-466_Week11_output.txt"))
    return [
        ("h1", "1. Objective"),
        ("p", "To implement the RSA public-key cryptosystem in Python — key generation, modular "
              "encryption and decryption — to audit the security of small prime numbers by factoring "
              "the modulus and recovering the private key, and to explain how Public Key Infrastructure "
              "establishes that a public key genuinely belongs to its claimed owner."),
        ("h1", "2. Scenario"),
        ("p", "A junior analyst at a regional logistics firm must send confidential dispatch "
              "instructions such as &ldquo;ROUTE-A: HOLD TRUCK 14&rdquo; from a branch office to "
              "headquarters over an untrusted network. Two problems are found in the existing script: "
              "somebody tested it with small primes (p = 3, q = 11, giving n = 33), which makes the "
              "modulus trivial to factor, and the operations team asks how a recipient knows a public "
              "key really belongs to headquarters and not to an impostor."),
        ("h1", "3. RSA in five steps"),
        ("code", "1. choose primes      p, q\n"
                 "2. modulus            n = p*q\n"
                 "3. totient            phi(n) = (p-1)(q-1)\n"
                 "4. public exponent    e, with gcd(e, phi(n)) = 1\n"
                 "5. private exponent   d = e^-1 mod phi(n)\n\n"
                 "encrypt   c = m^e mod n\n"
                 "decrypt   m = c^d mod n\n\n"
                 "security rests on: factoring n back into p and q is hard"),
        ("p", "Public key (e, n) may be published freely; private key (d, n) must never leave the "
              "recipient. Anyone who can factor n recovers phi(n), hence d, hence the plaintext — which "
              "is precisely the audit performed in Task 2."),

        ("h1", "4. Task 1 — Key generation, encryption and decryption"),
        ("h2", "Stage A — the small-prime configuration (p = 3, q = 11)"),
        ("term", "Output — Stage A, small primes p = 3, q = 11", CMD, "\n".join([l for l in out.split("\n")
                            if any(k in l for k in ("p = 3, q = 11", "n = p*q", "phi(n) =",
                                                    "public exponent", "private exponent",
                                                    "Public key", "Private key", "Plaintext (compact",
                                                    "Numeric blocks", "Ciphertext (c =", "Decrypted blocks",
                                                    "Decrypted text", "[OK] Round-trip"))]).strip("\n")),
        ("p", "n = 33 is smaller than most printable ASCII codes, so characters are mapped to a compact "
              "alphabet of 25 symbols (A–Z and space) before encryption. Every block m must satisfy "
              "m &lt; n, otherwise the modular reduction destroys the character: for example "
              "ord('R') = 82 &equiv; 16 (mod 33), which no longer identifies 'R'."),
        ("h2", "Stage B — realistic scale (p = 61, q = 53)"),
        ("term", "Output — Stage B, larger primes p = 61, q = 53", CMD, "\n".join([l for l in out.split("\n")
                            if any(k in l for k in ("p = 61, q = 53", "n = 3233", "e = 7, d = 1783",
                                                    "Public key  (e, n) = (7, 3233)",
                                                    "Private key (d, n) = (1783, 3233)",
                                                    "Plaintext: ROUTE-A", "Ciphertext: [30",
                                                    "First 5 cipher", "Decrypted :", "[OK] Round-trip"))]).strip("\n")),
        ("table", ["Configuration", "n", "phi(n)", "e", "d", "Message", "Round trip"],
         [["small (3, 11)", "33", "20", "3", "7", "HOLD TRUCK", "recovered"],
          ["larger (61, 53)", "3233", "3120", "7", "1783",
           "ROUTE-A: HOLD TRUCK 14 - Fezan", "recovered"]],
         [30 * mm, 15 * mm, 17 * mm, 10 * mm, 15 * mm, CW - 122 * mm, 35 * mm]),
        ("p", "Both configurations decrypt back to the original text, and the message in Stage B carries "
              "the author's name as the task requires. The difference between them is not correctness but "
              "survivability: 3233 still fits every ASCII character, and 33 does not."),

        ("h1", "5. Task 2 — Security audit: breaking the small-prime example"),
        ("p", "An attacker who intercepts the public key (e = 3, n = 33) does not need the private key — "
              "she recomputes it. Trial division recovers both primes instantly, and from there the "
              "entire private key follows:"),
        ("term", "Output — the breach, factor n = 33 and recover d", CMD, "\n".join([l for l in out.split("\n")
                            if any(k in l for k in ("n = 33 = 3 * 11", "Recovered p =", "phi(n) = (p-1)",
                                                    "d = e^-1 mod phi", "Real private key d",
                                                    "[MATCH]", "intercepts ciphertext", "Recovered numeric blocks",
                                                    ">>> HOLD TRUCK", "[BREACH]"))]).strip("\n")),
        ("num", ["Factor n by trial division: 33 = 3 &times; 11.",
                 "Recompute phi(n) = (p&minus;1)(q&minus;1) = 2 &times; 10 = 20.",
                 "Derive d = e<sup>-1</sup> mod phi(n) = 3<sup>-1</sup> mod 20 = 7 — identical to the "
                 "legitimate private exponent.",
                 "Decrypt the intercepted ciphertext block by block and read the dispatch."]),
        ("warn", "Why small primes are insecure",
         "RSA's entire security argument is that factoring n is hard. n = 33 is about 5 bits: a "
         "handful of divisions factor it, by hand, in seconds. Real deployments use 2048-bit n "
         "(two ~1024-bit primes); no known classical algorithm factors that in feasible time. "
         "Small n also breaks the encoding itself — any character with ord(c) &ge; n wraps modulo n and "
         "decrypts to the wrong symbol, which is why n = 33 forced a 25-symbol alphabet. For a "
         "logistics firm, p = 3 / q = 11 means every dispatch on the untrusted network is readable by "
         "any eavesdropper."),

        ("h1", "6. Task 3 — Why encryption alone is not enough: the role of PKI"),
        ("h2", "The gap RSA leaves open"),
        ("p", "RSA guarantees confidentiality: only the holder of d can read what was encrypted with "
              "(e, n). It says nothing about <i>whose</i> key you are using. On an untrusted network the "
              "public key is just another message, and it can be replaced:"),
        ("num", ["Headquarters publishes its public key (e_HQ, n_HQ).",
                 "Eve intercepts it and substitutes her own key (e_E, n_E), keeping d_E.",
                 "The branch encrypts the dispatch with Eve's key, believing it is headquarters'.",
                 "Eve decrypts the dispatch, reads it, re-encrypts with the real (e_HQ, n_HQ) and "
                 "forwards it.",
                 "Headquarters decrypts successfully. Nobody notices. Eve has read everything."]),
        ("p", "This is the same key-distribution failure demonstrated in Lab 8 — a substituted public "
              "value — now applied to public-key cryptography rather than Diffie-Hellman."),
        ("h2", "How PKI closes it"),
        ("p", "A Public Key Infrastructure binds an identity to a public key through a certificate "
              "issued by a trusted Certificate Authority:"),
        ("code", "Cert_HQ = { HQ identity, (e_HQ, n_HQ), validity }\n"
                 "           signed with the CA's private key\n\n"
                 "Branch verifies:\n"
                 "  1. CA signature, using the CA public key already in its trust store\n"
                 "  2. certificate validity dates\n"
                 "  3. revocation status (CRL / OCSP)\n"
                 "  -> only then uses (e_HQ, n_HQ) from the certificate"),
        ("p", "Eve cannot forge the CA's signature, so she cannot produce a certificate that binds her "
              "key to the name &ldquo;Headquarters&rdquo;. The most she can do is forward the genuine "
              "certificate — which binds the key to HQ, not to her. Substitution fails at the "
              "verification step instead of succeeding silently."),
        ("table", ["Property", "Provided by raw RSA", "Provided by PKI"],
         [["Confidentiality of the dispatch", "yes (encrypt with public key)", "yes"],
          ["Proof the key belongs to HQ", "no", "yes — certificate signed by a CA"],
          ["Integrity of the key material", "no", "yes — signature covers the certificate"],
          ["Revocation of a compromised key", "no", "yes — CRL / OCSP"],
          ["Non-repudiation of signed messages", "no", "yes — CA-backed identity"]],
         [58 * mm, CW - 58 * mm - 45 * mm, 45 * mm]),
        ("callout", "The one-sentence answer for the viva",
         "Encryption protects the <b>message</b>; PKI protects the <b>key</b>. Over an untrusted network "
         "you need both — otherwise you are simply encrypting for whoever controls the channel."),

        ("h1", "7. Result summary"),
        ("table", ["Task", "Observation", "Outcome"],
         [["1 — small primes (3, 11)", "HOLD TRUCK encrypted to 10 integers and decrypted back",
           "correct but insecure"],
          ["1 — larger primes (61, 53)", "30 ciphertext integers for the named dispatch, recovered exactly",
           "correct"],
          ["2 — factor n = 33", "d = 7 recovered in millisecond-scale trial division, dispatch read",
           "breach demonstrated"],
          ["3 — PKI analysis", "substituted key blocked by certificate verification",
           "explained"]],
         [46 * mm, CW - 46 * mm - 33 * mm, 33 * mm]),

        ("h1", "8. Viva questions"),
        ("h2", "Q. Why must e be coprime with phi(n)?"),
        ("p", "Because d is defined as the modular inverse of e modulo phi(n), and an inverse exists only "
              "when gcd(e, phi(n)) = 1. If they share a factor, no d satisfies e&middot;d &equiv; 1, and "
              "decryption cannot invert encryption."),
        ("h2", "Q. Why does decryption work at all — what is the identity behind it?"),
        ("p", "Euler's theorem: for m coprime to n, m^phi(n) &equiv; 1 (mod n). Since e&middot;d = 1 + "
              "k&middot;phi(n), raising the ciphertext gives c^d = m^(ed) = m&middot;(m^phi(n))^k "
              "&equiv; m (mod n), so the original block comes back."),
        ("h2", "Q. What exactly must an attacker do to break RSA?"),
        ("p", "Factor n into p and q. From p and q the totient follows, then d by modular inversion — no "
              "brute force over keys is needed. That is why key size is the whole game: 33 falls in "
              "microseconds, 2048-bit moduli do not fall at all with classical algorithms."),
        ("h2", "Q. Why is character-by-character encryption wrong for real messages?"),
        ("p", "It is a deterministic, textbook RSA scheme: identical plaintext blocks produce identical "
              "ciphertext blocks (the dispatch leaks its own structure — the repeated space and letters "
              "show up as repeated integers), and it is malleable. Real systems use padding and block "
              "encoding — OAEP for encryption, PSS for signatures — with a modulus far larger than one "
              "character."),
        ("h2", "Q. What does a certificate actually contain?"),
        ("p", "The subject identity, the subject's public key, the issuer, a validity period, a serial "
              "number and extensions, all covered by the CA's digital signature. The signature is what "
              "makes the binding verifiable by anyone holding the CA's public key."),
        ("h2", "Q. Encryption with a certificate versus signing with it — what is the difference?"),
        ("p", "Encrypting to the key in a certificate gives confidentiality to the certificate holder. "
              "Signing with the matching private key gives authentication and non-repudiation, and it is "
              "verified with the public key from the certificate. Both rely on the same identity binding."),

        ("h1", "9. Conclusion"),
        ("p", "The RSA workflow is implemented and verified end to end: key generation, modular "
              "encryption and decryption behave correctly at both scales, and the dispatch carrying the "
              "author's name survives the round trip. The audit then shows the other half of the lesson — "
              "with n = 33 the private key is recoverable in a few divisions, so the ciphertext is "
              "effectively plaintext. And even with a strong modulus, encryption alone cannot tell the "
              "branch whether the key it holds belongs to headquarters; that assurance comes from PKI, "
              "not from the mathematics of RSA."),

        ("pagebreak",),
        ("h1", "Appendix A — Complete source listing"),
        ("code", code),
        ("h1", "Appendix B — Complete console output"),
        ("termchunks", "Appendix — complete console output", CMD, out),
    ]


def _dump_manifest():
    import json
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shots", "manifest.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    seen, out = set(), []
    for m in MANIFEST:
        if m["name"] not in seen:
            seen.add(m["name"]); out.append(m)
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("manifest:", len(out), "blocks ->", path)


if __name__ == "__main__":
    build(8, dict(
        out=os.path.join(BASE, "LAB 8", "Information_Security_Lab_Manual_08.pdf"),
        doc_title="Information Security Lab Manual 08",
        lab_no_str="08",
        cover_title="Key Distribution Problem — Diffie-Hellman Key Exchange and the "
                    "Man-in-the-Middle Attack",
        subtitle="A working Diffie-Hellman exchange, a successful MITM by Eve, and the reason "
                 "unauthenticated key exchange cannot detect her.",
        context="Lab Manual # 8 — Key Distribution Problem (Week 08 task sheet)",
        head="Information Security Lab  |  Lab Manual 08  -  Key Distribution: Diffie-Hellman & MITM",
        blocks=lab8_blocks,
    ))
    build(9, dict(
        out=os.path.join(BASE, "LAB 9", "Information_Security_Lab_Manual_09.pdf"),
        doc_title="Information Security Lab Manual 09",
        lab_no_str="09",
        cover_title="Cryptographic Mathematics — Chinese Remainder Theorem (Naive Approach)",
        subtitle="Solving a system of simultaneous congruences by exhaustive search, and why "
                 "the constructive form replaced it.",
        context="Lab Manual # 9 — Cryptographic Math (Week 09 task sheet)",
        head="Information Security Lab  |  Lab Manual 09  -  Cryptographic Math: Chinese Remainder Theorem",
        blocks=lab9_blocks,
    ))
    build(11, dict(
        out=os.path.join(BASE, "LAB 11", "Information_Security_Assignment_02_RSA.pdf"),
        doc_title="Information Security Lab - Assignment 02 (RSA)",
        lab_no_str="Assignment 02",
        cover_title="RSA Public-Key Cryptosystem — Key Generation, a Small-Prime Security "
                    "Audit, and the Role of PKI",
        subtitle="Encrypting a dispatch over an untrusted network, breaking it by factoring n = 33, "
                 "and the certificate chain that raw RSA cannot provide.",
        context="Assignment # 2 — RSA (the Lab 11 task sheet, submitted as Assignment 2)",
        head="Information Security Lab  |  Assignment 02  -  RSA, Small-Prime Audit & PKI",
        blocks=lab11_blocks,
    ))
    _dump_manifest()
