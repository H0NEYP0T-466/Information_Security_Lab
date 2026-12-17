#!/usr/bin/env python3
"""
Produce comment-free copies of the three task scripts for the report listing.
Removes # line comments, trailing comments and docstrings, then checks that the
cleaned file still runs and prints the same number of lines as the original.

Originals in this folder are left untouched (the assignment asks for
well-commented source); the cleaned copies live in ./listing/.
"""

import ast
import io
import os
import subprocess
import tokenize

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "listing")
os.makedirs(OUT, exist_ok=True)

FILES = ["task1_elgamal.py", "task2_k_reuse_attack.py", "task3_random_k.py"]


def strip_comments(src: str) -> str:
    """Remove COMMENT tokens and blank lines left behind."""
    out = []
    tokens = list(tokenize.generate_tokens(io.StringIO(src).readline))
    drop_lines = set()
    for tok in tokens:
        if tok.type == tokenize.COMMENT:
            drop_lines.add(tok.start[0])
    for lineno, line in enumerate(src.splitlines(), 1):
        if lineno in drop_lines:
            code_part = line.split("#")[0].rstrip()
            # keep the line only if real code remains before the comment
            if not code_part.strip():
                continue
            out.append(code_part)
        else:
            out.append(line.rstrip())
    return "\n".join(out) + "\n"


def strip_docstrings(src: str) -> str:
    """Remove module, class and function docstrings (bare string expressions)."""
    tree = ast.parse(src)
    lines = src.splitlines()
    kill = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            body = getattr(node, "body", [])
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                    and isinstance(body[0].value.value, str):
                for ln in range(body[0].lineno, body[0].end_lineno + 1):
                    kill.add(ln)
    return "\n".join(l for i, l in enumerate(lines, 1) if i not in kill) + "\n"


def squeeze_blank(src: str) -> str:
    out, blank = [], 0
    for line in src.splitlines():
        if line.strip():
            blank = 0
            out.append(line)
        else:
            blank += 1
            if blank <= 1:
                out.append("")
    while out and not out[0].strip():
        out.pop(0)
    return "\n".join(out).rstrip() + "\n"


for name in FILES:
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        src = f.read()

    clean = squeeze_blank(strip_comments(strip_docstrings(src)))
    ast.parse(clean)                     # must still be valid Python

    dest = os.path.join(OUT, name)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(clean)

    orig_run = subprocess.run(["python3", os.path.join(HERE, name)],
                              capture_output=True, text=True)
    clean_run = subprocess.run(["python3", dest], capture_output=True, text=True)
    orig_lines = len(orig_run.stdout.splitlines())
    clean_lines = len(clean_run.stdout.splitlines())
    print(f"{name}: {len(src.splitlines())} -> {len(clean.splitlines())} lines · "
          f"exit {clean_run.returncode} · stdout lines {clean_lines} (original {orig_lines})")
    if clean_run.returncode != 0:
        print(clean_run.stderr[-500:])
