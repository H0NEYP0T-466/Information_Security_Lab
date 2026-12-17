# Security Policy

## Scope

This repository contains **educational cryptography coursework**: textbook implementations of classical ciphers, stream/block ciphers, hash attacks, key exchange, RSA/ECC, X.509/PKI and a blockchain prototype.

- The implementations use **deliberately small parameters and weak defaults** so the math stays observable. They are **not production-safe** and must never be used to protect real data.
- The committed PEM keys, certificates and signatures are **lab-generated throwaway artifacts** produced by the solution scripts. They protect nothing and hold no value.
- Reports about the *pedagogical* correctness of an implementation (e.g. a better attack demo) are welcome as regular issues, not security reports.

## Reporting a Vulnerability

If you find an actual defect in the code — a script that misbehaves, destroys files, or does something outside its stated lab scope — please report it responsibly:

1. **Do not open a public issue** for anything you believe is exploitable.
2. Email **fa-23-bscs-466@lgu.edu.pk** with:
   - the lab/folder affected
   - steps to reproduce
   - expected vs actual behavior
   - any relevant output transcripts

You may also open a private GitHub security advisory via the repository's **Security** tab.

## Handling Policy

- Acknowledgement within **72 hours**.
- Fix or mitigation within **14 days** for confirmed defects.
- The reporter is credited in the fixing commit (unless they prefer otherwise).
- Reports about intentionally-weak educational parameters will be closed as `wontfix` with an explanation — the weakness *is* the lesson.
