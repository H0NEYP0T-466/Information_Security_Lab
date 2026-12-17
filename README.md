# 🔐 Information_Security_Lab

<p align="center">

  <!-- Core -->
  ![GitHub License](https://img.shields.io/github/license/H0NEYP0T-466/Information_Security_Lab?style=for-the-badge&color=brightgreen)  
  ![GitHub Stars](https://img.shields.io/github/stars/H0NEYP0T-466/Information_Security_Lab?style=for-the-badge&color=yellow)  
  ![GitHub Forks](https://img.shields.io/github/forks/H0NEYP0T-466/Information_Security_Lab?style=for-the-badge&color=blue)  
  ![GitHub Issues](https://img.shields.io/github/issues/H0NEYP0T-466/Information_Security_Lab?style=for-the-badge&color=red)  
  ![GitHub Pull Requests](https://img.shields.io/github/issues-pr/H0NEYP0T-466/Information_Security_Lab?style=for-the-badge&color=orange)  
  ![Contributions Welcome](https://img.shields.io/badge/Contributions-Welcome-brightgreen?style=for-the-badge)

  <!-- Activity -->
  ![Last Commit](https://img.shields.io/github/last-commit/H0NEYP0T-466/Information_Security_Lab?style=for-the-badge&color=purple)  
  ![Commit Activity](https://img.shields.io/github/commit-activity/m/H0NEYP0T-466/Information_Security_Lab?style=for-the-badge&color=teal)  
  ![Repo Size](https://img.shields.io/github/repo-size/H0NEYP0T-466/Information_Security_Lab?style=for-the-badge&color=blueviolet)  
  ![Code Size](https://img.shields.io/github/languages/code-size/H0NEYP0T-466/Information_Security_Lab?style=for-the-badge&color=indigo)

  <!-- Languages -->
  ![Top Language](https://img.shields.io/github/languages/top/H0NEYP0T-466/Information_Security_Lab?style=for-the-badge&color=critical)  
  ![Languages Count](https://img.shields.io/github/languages/count/H0NEYP0T-466/Information_Security_Lab?style=for-the-badge&color=success)

  <!-- Community -->
  ![Documentation](https://img.shields.io/badge/Docs-Available-green?style=for-the-badge&logo=readthedocs&logoColor=white)  
  ![Open Source Love](https://img.shields.io/badge/Open%20Source-%E2%9D%A4-red?style=for-the-badge)

</p>

Complete Information Security lab work — **Fall 2026, BSCS 7th semester, Lahore Garrison University** (Reg. Fall-23-BSCS-466). Fourteen labs + an Open-Ended Lab + two assignments covering the full applied-cryptography arc: classical ciphers → stream & block ciphers → hashes → blockchain → key exchange → RSA/ECC → certificates & PKI.

Every lab ships a Python solution with captured terminal output, the generated lab manual (PDF) and the week's task sheet. All fourteen manuals are also compiled into one book.

## 🔗 Links

- [Repository](https://github.com/H0NEYP0T-466/Information_Security_Lab)
- [Issues](https://github.com/H0NEYP0T-466/Information_Security_Lab/issues)
- [Pull Requests](https://github.com/H0NEYP0T-466/Information_Security_Lab/pulls)
- [Contributing Guidelines](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)

## 📑 Table of Contents

- [Installation](#-installation)
- [Usage](#-usage)
- [Features](#-features)
- [Folder Structure](#-folder-structure)
- [Contributing](#-contributing)
- [License](#-license)
- [Security](#-security)
- [Code of Conduct](#-code-of-conduct)
- [Tech Stack](#-tech-stack)
- [Dependencies & Packages](#-dependencies--packages)

## 🚀 Installation

**Prerequisites**

- Python 3.10+ (developed on 3.12)
- Git

**Setup**

```bash
git clone https://github.com/H0NEYP0T-466/Information_Security_Lab.git
cd Information_Security_Lab

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# runtime dependencies (needed by LAB 5 and LAB 12–14)
pip install cryptography pycryptodome

# optional — only if you want to regenerate the lab manual PDFs
pip install reportlab python-docx pillow
```

Most labs (1–4, 6–11, OEL) run on the Python standard library alone.

## ⚡ Usage

Every lab is self-contained. Run a solution directly:

```bash
# Diffie–Hellman man-in-the-middle demo
python "LAB 8/solution/Fall-23-BSCS-466_Week08_DH_MITM.py"

# RSA (submitted as Assignment 02)
python "LAB 11/solution/Fall-23-BSCS-466_Week11_RSA.py"

# blockchain proof-of-work + 51% attack (Open-Ended Lab)
python "OEL/solution/blockchain_oel.py"
```

Each solution prints to stdout **and** writes a captured transcript next to itself (`*_output.txt`) — the committed outputs are exactly what the lab manuals embed.

### Lab Index

| Lab | Topic | Solution | Manual |
|-----|-------|----------|--------|
| LAB(1) | Python fundamentals | `LAB(1)/Code/` | [PDF](LAB%281%29/Information_Security_Lab_Manual_01.pdf) |
| LAB(2) | Birthday paradox · merge sort · key extraction | `LAB(2)/Code/` | [PDF](LAB%282%29/Information_Security_Lab_Manual_02.pdf) |
| LAB 3 | Classical ciphers — affine, multiplicative, transposition | [task scripts](LAB%203/Code/) | [PDF](LAB%203/Information_Security_Lab_Manual_03.pdf) |
| LAB 4 | Stream ciphers — ARC4/Vernam, XOR + Salsa20, cipher attack | [solution/](LAB%204/Code/) | [PDF](LAB%204/Information_Security_Lab_Manual_04.pdf) |
| LAB 5 | Block ciphers — DES, AES, meet-in-the-middle | [solution/](LAB%205/solution/) | [PDF](LAB%205/Information_Security_Lab_Manual_05.pdf) |
| LAB 6 | Hashes — birthday attack, SHA-256, PBKDF2, salting | [solution/](LAB%206/solution/) | [PDF](LAB%206/Information_Security_Lab_Manual_06.pdf) |
| LAB 7 | Blockchain — mining rewards, P2P network | [solution/](LAB%207/solution/) | [PDF](LAB%207/Information_Security_Lab_Manual_07.pdf) |
| LAB 8 | Diffie–Hellman key exchange + MITM | [solution/](LAB%208/solution/) | [PDF](LAB%208/Information_Security_Lab_Manual_08.pdf) |
| LAB 9 | Chinese Remainder Theorem | [solution/](LAB%209/solution/) | [PDF](LAB%209/Information_Security_Lab_Manual_09.pdf) |
| LAB 10 | ElGamal + k-reuse attack | [solution/](LAB%2010/solution/) | [PDF](LAB%2010/Fall-23-BSCS-466_Week_10_ElGamal.pdf) |
| LAB 11 | RSA — **Assignment 02** | [solution/](LAB%2011/solution/) | [PDF](LAB%2011/Information_Security_Assignment_02_RSA.pdf) |
| LAB 12 | Elliptic Curve Cryptography — **Assignment 03** | [solution/](LAB%2012/solution/) | [PDF](LAB%2012/Information_Security_Assignment_03_ECC.pdf) |
| LAB 13 | X.509 certificates — expiry, revocation, CRL | [solution/](LAB%2013/solution/) | [PDF](LAB%2013/Information_Security_Lab_Manual_13.pdf) |
| LAB 14 | PKI — CA root, CSR, certificate lifecycle | [solution/](LAB%2014/solution/) | [PDF](LAB%2014/Information_Security_Lab_Manual_14.pdf) |
| OEL | Blockchain integrity & consensus — PoW, tampering, 51% | [solution/](OEL/solution/) | [PDF](OEL/Information_Security_Lab_OEL.pdf) |

All fourteen manuals + the OEL, merged into one 164-page book: [MERGED/Information_Security_Lab_Manuals_Complete_Fall23-BSCS-466.pdf](MERGED/Information_Security_Lab_Manuals_Complete_Fall23-BSCS-466.pdf)

## ✨ Features

- **14 labs + OEL + 2 assignments** — the whole undergraduate applied-crypto sequence in one repo
- **Attacks implemented, not just described** — Diffie–Hellman MITM, ElGamal k-reuse, birthday attack, DES meet-in-the-middle, blockchain tampering & 51% attack
- **Real artifacts** — X.509 certs, CSRs, CRLs, PEM/DER keypairs, signatures committed under each lab's `solution/artifacts/`
- **Generated lab manuals** — every manual is produced by a Python script (`reportlab` + `python-docx`), so the book is reproducible from source
- **Captured outputs** — every solution commits its terminal transcript, so results are verifiable without re-running
- **One-command compile** — the complete manual book is rebuilt from the per-lab generators

## 📂 Folder Structure

```
Information_Security_Lab/
├── LAB(1)/                  # Python fundamentals (factorial, fibonacci, grading…)
├── LAB(2)/                  # Birthday paradox, merge sort, key extraction
├── LAB 3/                   # Classical ciphers
├── LAB 4/                   # Stream ciphers
├── LAB 5/                   # Block ciphers (DES/AES/MITM)
├── LAB 6/                   # Hash functions & password stretching
├── LAB 7/                   # Blockchain basics (mining, P2P)
├── LAB 8/                   # Diffie–Hellman + MITM
├── LAB 9/                   # Chinese Remainder Theorem
├── LAB 10/                  # ElGamal + k-reuse attack
├── LAB 11/                  # RSA (Assignment 02)
├── LAB 12/                  # ECC (Assignment 03)
├── LAB 13/                  # X.509 certificates & revocation
├── LAB 14/                  # PKI & certificate lifecycle
├── OEL/                     # Open-Ended Lab — blockchain integrity & consensus
├── MERGED/                  # all manuals compiled into one 164-page book
├── _build/                  # manual factory — generators for labs 8–14
└── .github/                 # issue forms + PR template
```

Each lab folder follows the same shape:

```
LAB N/
├── Information_Security_Lab_Manual_NN.pdf   # generated manual
├── Week_NN_Task.docx                        # the week's task sheet
├── generate_labN_manual.py                  # manual generator (labs 1–7)
└── solution/
    ├── Fall-23-BSCS-466_*.py                # the solution
    ├── *_output.txt                         # captured terminal output
    ├── artifacts/                           # keys, certs, signatures (labs 12–14)
    └── shots/                               # embedded screenshots
```

> Lab numbering note: the RSA task (Lab 11) and ECC task (Lab 12) were formally submitted as **Assignment 02** and **Assignment 03** respectively — both the lab-labelled and assignment-labelled documents are kept.

## 🤝 Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for the fork → branch → pull-request flow, code style and manual-regeneration rules. Bug reports and feature requests go through the [issue forms](https://github.com/H0NEYP0T-466/Information_Security_Lab/issues/new/choose).

## 📜 License

Distributed under the MIT License — see [LICENSE](LICENSE).

## 🛡 Security

The crypto here is **educational** — textbook implementations with deliberately weak parameters for demonstration. Do not ship any of it to production. Vulnerabilities in the code itself can be reported per [SECURITY.md](SECURITY.md).

## 📏 Code of Conduct

This project follows the [Contributor Covenant v2.1](CODE_OF_CONDUCT.md). Be respectful, report unacceptable behavior.

## 🛠 Tech Stack

**Languages**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)

**Frameworks & Libraries**

![Cryptography](https://img.shields.io/badge/PyCA%20Cryptography-6B4FBB?style=for-the-badge&logoColor=white)
![PyCryptodome](https://img.shields.io/badge/PyCryptodome-2B5B84?style=for-the-badge&logoColor=white)
![ReportLab](https://img.shields.io/badge/ReportLab-C4342B?style=for-the-badge&logoColor=white)
![python-docx](https://img.shields.io/badge/python--docx-2B579A?style=for-the-badge&logoColor=white)
![Pillow](https://img.shields.io/badge/Pillow-0A5C29?style=for-the-badge&logo=pillow&logoColor=white)

**Tools**

![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)

## 📦 Dependencies & Packages

<details open>
<summary><b>Runtime Dependencies</b></summary>

<br>

[cryptography](https://pypi.org/project/cryptography/) — X.509, EC keys, signatures (labs 12–14, OEL)  
![cryptography](https://img.shields.io/pypi/v/cryptography?style=for-the-badge&label=cryptography)

[pycryptodome](https://pypi.org/project/pycryptodome/) — DES/AES block ciphers (lab 5)  
![pycryptodome](https://img.shields.io/pypi/v/pycryptodome?style=for-the-badge&label=pycryptodome)

</details>

<details>
<summary><b>Dev / Build Dependencies</b> — manual generation only</summary>

<br>

[reportlab](https://pypi.org/project/reportlab/) — manual PDF rendering  
![reportlab](https://img.shields.io/pypi/v/reportlab?style=for-the-badge&label=reportlab)

[python-docx](https://pypi.org/project/python-docx/) — task-sheet & OEL docx building  
![python-docx](https://img.shields.io/pypi/v/python-docx?style=for-the-badge&label=python-docx)

[pillow](https://pypi.org/project/pillow/) — screenshot embedding  
![pillow](https://img.shields.io/pypi/v/pillow?style=for-the-badge&label=pillow)

</details>

> No lockfile is committed — the labs are version-agnostic and run against current PyPI releases.

<p align="center">Made with ❤ by <a href="https://github.com/H0NEYP0T-466">H0NEYP0T-466</a></p>
