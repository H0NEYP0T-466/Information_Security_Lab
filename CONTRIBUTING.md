# Contributing to Information_Security_Lab

Thanks for interest in improving the lab collection. This repo is coursework, but it is maintained like software: every lab has a solution, a captured output and a generated manual, and all three should stay in sync.

## 🛠 How to Contribute

1. **Fork** the repository and clone your fork:
   ```bash
   git clone https://github.com/<your-username>/Information_Security_Lab.git
   cd Information_Security_Lab
   ```
2. **Create a branch** for your change:
   ```bash
   git checkout -b fix/lab8-mitm-logging
   ```
3. **Make the change** — see the rules below for what a complete change looks like.
4. **Run the affected lab script(s)** and confirm the output still matches the committed transcript (or update the transcript deliberately).
5. **Commit** with a clear message (`fix:`, `feat:`, `docs:`, `refactor:` prefixes preferred).
6. **Open a Pull Request** against `master` using the PR template.

## 📏 Code Style

- **Python, PEP 8.** Keep solutions readable — these files double as study material.
- One solution script per task, named `Fall-23-BSCS-466_<WeekNN>_<Topic>.py` (or the established per-lab convention).
- Solutions must run on the **Python standard library** unless the task genuinely requires `cryptography` or `pycryptodome` — and then the import stays inside that lab only.
- Print human-readable step-by-step output; the terminal transcript is part of the deliverable.
- Deterministic where possible: seed RNG, avoid timestamps in output so transcripts stay stable.

## 📦 Adding or Changing a Lab

A complete lab change includes **all three artifacts**:

| Artifact | Where | Rule |
|----------|-------|------|
| Solution | `LAB N/solution/` | Runnable end-to-end, no manual steps |
| Output transcript | `LAB N/solution/*_output.txt` | Re-capture after any code change |
| Lab manual | `LAB N/Information_Security_Lab_Manual_NN.pdf` | Regenerate with the lab's generator script |

Manuals are **generated, never hand-edited**. Labs 1–7 regenerate via `generate_labN_manual.py` inside the lab folder; labs 8–14 via the scripts in `_build/`. Regeneration needs `reportlab`, `python-docx` and `pillow`.

## 🐛 Bug Reports

Use the **Bug report** issue form. Include:

- the exact lab folder and script
- steps to reproduce (commands, not descriptions)
- expected vs actual behavior
- your OS + Python version
- the relevant slice of the captured transcript

## 💡 Feature Requests

Use the **Feature request** issue form. State the problem first, then the proposed solution, alternatives you considered, and what you'd consider out of scope.

## 🧪 Testing

There is no test suite — the **captured output transcripts are the tests**. If your change alters a transcript, re-run the script and commit the new output, and say so in the PR.

## 📚 Documentation

- README changes are welcome (fixes to the lab index table, clearer install steps).
- If you add a lab, add its row to the Lab Index table in the README.
