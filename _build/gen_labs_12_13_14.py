#!/usr/bin/env python3
"""
Information Security Lab — Lab Manuals 12, 13, 14 generator.

Same house style as Labs 08/09/11 (reuses the shared infra through import):
reportlab, A4, Times body, Courier code boxes, real terminal screenshots,
real stdout only.

Run:  /home/honeypot/Univeristy_Data/IS(L)/_build/.venv/bin/python gen_labs_12_13_14.py
"""

import os
import sys

BUILD = "/home/honeypot/Univeristy_Data/IS(L)/_build"
sys.path.insert(0, BUILD)

from gen_labs_8_9_11 import (  # noqa: E402
    BASE, CW, MANIFEST, _dump_manifest, build, read,
)
from reportlab.lib.units import mm  # noqa: E402

SEP = "=" * 78


def section(out, title):
    """Extract a section's console text by its banner title.

    The output is SEP / title / SEP / content, repeated — so after split(SEP)
    titles land on odd indices and their content on the even index after.
    """
    blocks = out.split(SEP)
    for k in range(1, len(blocks) - 1, 2):
        if title in blocks[k]:
            return blocks[k + 1].strip("\n")
    raise KeyError(title)


# ===================================================================== LAB 12
def lab12_blocks(sol_dir):
    CMD = "python3 Fall-23-BSCS-466_Lab12_ecc.py"
    code = read(os.path.join(sol_dir, "Fall-23-BSCS-466_Lab12_ecc.py"))
    out = read(os.path.join(sol_dir, "Fall-23-BSCS-466_Lab12_output.txt"))
    return [
        ("h1", "1. Objective"),
        ("p", "To implement elliptic curve arithmetic over a prime field from scratch — point "
              "addition, point doubling and double-and-add scalar multiplication — and then build "
              "the Elliptic Curve Digital Signature Algorithm (ECDSA) on top of it: sign a message "
              "carrying the author's name with a private key, verify it with the public key, and "
              "reject tampered messages, wrong keys and altered signatures. A second track repeats "
              "the signing round trip on secp256k1 through the <tt>cryptography</tt> library."),

        ("h1", "2. Background: the curve and the group law"),
        ("p", "An elliptic curve over a prime field is the set of solutions to y&sup2; = x&sup3; + ax + b "
              "mod p, together with a point at infinity O that acts as the group identity. The "
              "discriminant 4a&sup3; + 27b&sup2; &ne; 0 mod p guarantees the curve is non-singular. "
              "This lab uses y&sup2; = x&sup3; - x + 1 mod 751 with generator G = (4, 184), whose "
              "order is n = 364. Two geometric rules define the group:"),
        ("code", "addition P + Q (P != Q):  slope m = (y2 - y1) / (x2 - x1)\n"
                 "doubling 2P:              slope m = (3x1^2 + a) / (2 y1)\n"
                 "in both cases:            x3 = m^2 - x1 - x2\n"
                 "                          y3 = m (x1 - x3) - y1        (all mod p)"),
        ("p", "Division is multiplication by the modular inverse (extended Euclid), so every formula "
              "stays inside integers. Scalar multiplication kP is computed by <b>double-and-add</b>: "
              "walk the bits of k, doubling the accumulator for every bit and adding P for every 1 — "
              "O(log k) operations instead of k. ECDSA sits on top:"),
        ("code", "sign (private d, nonce k):  R = k*G,  r = R.x mod n,\n"
                 "                            s = k^-1 (H(m) + d r) mod n\n"
                 "verify (public Q = d*G):    w = s^-1 mod n\n"
                 "                            X = (H(m) w) G + (r w) Q\n"
                 "                            accept iff X.x mod n == r"),
        ("callout", "The composite-order trap this lab hit for real",
         "Textbook ECDSA assumes the group order n is prime, which makes every nonzero k and s "
         "automatically invertible mod n. This curve's order is n = 364 = 2^2 x 7 x 13 — composite — "
         "so a nonce whose signature s shares a factor with n makes s^-1 not exist and verification "
         "crashes. The signer therefore re-rolls k until both k and s are invertible mod n, and the "
         "verifier treats a non-invertible s as a malformed signature rather than an exception."),
        ("pagebreak",),

        ("h1", "3. Q1 — Point addition P + Q"),
        ("p", "P = 88G and Q = 271G are computed first, then added. The program checks the two "
              "properties the group law must satisfy: commutativity (Q + P = P + Q) and the inverse "
              "law ((P + Q) + (-Q) = P)."),
        ("term", "Output — point addition, both group laws verified", CMD,
         section(out, "Q1 — Point addition")),

        ("h1", "4. Q2 — Point doubling 2P"),
        ("p", "Doubling uses the tangent at P instead of the chord through two points. The check "
              "compares the dedicated doubling formula against plain P + P — they must agree, since "
              "P + P <i>is</i> a doubling."),
        ("term", "Output — doubling matches addition", CMD,
         section(out, "Q2 — Point doubling")),

        ("h1", "5. Q3 — Scalar multiplication kP (double-and-add)"),
        ("p", "k = 33 is multiplied the fast way (double-and-add) and the slow way (33 repeated "
              "additions); both must land on the same point. A second check verifies associativity, "
              "3(7G) = (3·7)G, the property ECDSA's verify equation relies on."),
        ("term", "Output — double-and-add matches repeated addition", CMD,
         section(out, "Q3 — Scalar multiplication")),

        ("h1", "6. Q4 + Q5 — ECDSA signing and verification"),
        ("p", "The private key d = 270 seeds the public key Q = d·G = (531, 354). The message carries "
              "the author's name: <i>\"Elliptic curve lab signed by Muhammad Fezan\"</i>. The signer "
              "picks the nonce k, computes R = kG and the signature (r, s); the verifier recomputes "
              "X = u1·G + u2·Q and accepts only if X.x mod n == r. Three negative controls follow: "
              "an altered message, a wrong public key, and a signature with s increased by one — "
              "each must be rejected."),
        ("term", "Output — signature produced, verified, and three forgeries rejected", CMD,
         section(out, "Q4 + Q5 — ECDSA")),

        ("h1", "7. Q6 — Consolidated test results"),
        ("p", "The program asserts every property inline, then prints a consolidated scorecard:"),
        ("term", "Output — 12 of 12 tests pass", CMD,
         section(out, "Q6 — Consolidated")),

        ("h1", "8. Track B — the same round trip on secp256k1 via the library"),
        ("p", "Everything above was built from scratch to show the mathematics. Track B signs the "
              "same message with the production library on secp256k1 — the Bitcoin curve — to prove "
              "the round trip is not an artifact of the toy parameters. One API note: cryptography "
              ">= 51 exposes SECP256K1 as a class, older versions as a singleton, so the code "
              "handles both."),
        ("term", "Output — library ECDSA verifies, altered message rejected", CMD,
         section(out, "TRACK B — ECDSA with the cryptography library")),

        ("h1", "9. Result summary"),
        ("table", ["Check", "Observed", "Verdict"],
         [["Point addition P + Q = (162, 704)", "commutative, inverse law holds", "pass"],
          ["Doubling 2P = (657, 466)", "matches P + P", "pass"],
          ["Scalar 33G = (711, 410)", "double-and-add = repeated add", "pass"],
          ["ECDSA sign/verify", "r = 129, s = 1, verification PASSED", "pass"],
          ["Altered message / wrong key / s+1", "all three REJECTED", "pass"],
          ["Library secp256k1 round trip", "verified, tamper rejected", "pass"],
          ["Composite-order re-roll", "k re-rolled until s invertible mod 364", "pass"]],
         [66 * mm, CW - 66 * mm - 22 * mm, 22 * mm]),

        ("h1", "10. Viva questions"),
        ("h2", "Q. Why is the order n = 364 a problem for ECDSA?"),
        ("p", "Verification needs s^-1 mod n. When n is prime every s in 1..n-1 is invertible, but "
              "364 = 4 x 7 x 13, so a signature s sharing a factor with 364 has no inverse and the "
              "verifier would crash. The fix is not exotic: the signer re-rolls the nonce until the "
              "resulting s is invertible, and the verifier declines non-invertible signatures. Real "
              "curves (secp256k1, P-256) have prime order, which is exactly why the textbook never "
              "mentions this."),
        ("h2", "Q. What does the nonce k leak if reused?"),
        ("p", "Everything. Two signatures over different messages with the same k give two equations "
              "s1 = k^-1(e1 + d r) and s2 = k^-1(e2 + d r); subtracting eliminates k^-1 and d falls "
              "out immediately. This is how the PlayStation 3 signing key was recovered. Production "
              "systems derive k deterministically from the message and the private key (RFC 6979) "
              "so reuse cannot happen by a bad random generator."),
        ("h2", "Q. Why double-and-add instead of adding P k times?"),
        ("p", "Cost. Adding k times is O(k) group operations; double-and-add is O(log k). For a "
              "256-bit scalar that is ~256 doublings plus ~128 additions instead of 10^77 — the "
              "difference between microseconds and heat death of the universe."),
        ("h2", "Q. What exactly does a signature commit to?"),
        ("p", "The hash of the message. H(m) is inside the signed quantity, so any change to the "
              "message changes e, which changes the required X — verification fails. The signature "
              "also binds the public key through Q = dG appearing in the verify equation, which is "
              "why the wrong-key control fails."),

        ("h1", "11. Conclusion"),
        ("p", "The group law behaves exactly as the theory predicts, and ECDSA built on top of it "
              "signs a message carrying the author's name and rejects every forgery tried — altered "
              "message, wrong key, tampered s. The lab also hit a real-world edge the textbook skips: "
              "a composite group order breaks the invertibility assumption, and the fix (re-rolling "
              "the nonce, treating non-invertible s as malformed) is itself a lesson in why "
              "production curves are chosen with prime order. The library track confirms the same "
              "protocol on secp256k1, so the result is not a toy artifact."),

        ("pagebreak",),
        ("h1", "Appendix A — Complete source listing"),
        ("cap", "Fall-23-BSCS-466_Lab12_ecc.py"),
        ("code", code),
        ("h1", "Appendix B — Complete console output"),
        ("termchunks", "Appendix — complete console output", CMD, out),
    ]


# ===================================================================== LAB 13
def lab13_blocks(sol_dir):
    CMD = "python3 Fall-23-BSCS-466_Lab13_certificates.py"
    code = read(os.path.join(sol_dir, "Fall-23-BSCS-466_Lab13_certificates.py"))
    out = read(os.path.join(sol_dir, "Fall-23-BSCS-466_Lab13_output.txt"))
    return [
        ("h1", "1. Objective"),
        ("p", "To implement digital certificate generation, validation and revocation in Python with "
              "the <tt>cryptography</tt> library: an RSA key pair and a self-signed X.509 certificate "
              "whose Common Name is the author's name, validation by signature and validity period, "
              "a Certificate Revocation List containing a revoked certificate, and the valid / "
              "expired / revoked scenarios exercised end to end."),

        ("h1", "2. Background: what a certificate actually is"),
        ("p", "An X.509 certificate binds an identity (a distinguished name: C, ST, L, O, CN) to a "
              "public key, and a signature over that binding. The signature is made by the "
              "<b>issuer</b> — for a self-signed certificate the subject signs itself; for a "
              "CA-issued certificate the issuer is the Certificate Authority, whose own certificate "
              "is the trust anchor. A verifier does four checks, and a certificate is only as "
              "trustworthy as the weakest one:"),
        ("table", ["Check", "Question it answers", "How"],
         [["Signature", "did the issuer really sign this?",
           "verify signature over tbs_certificate_bytes with the issuer's public key"],
          ["Validity window", "is today inside not_before .. not_after?",
           "compare against the current UTC time"],
          ["Chain", "does the issuer's certificate vouch for the issuer?",
           "walk up to a self-signed trust anchor"],
          ["Revocation", "has the issuer withdrawn this certificate?",
           "look the serial number up in the CA's CRL"]],
         [24 * mm, 62 * mm, CW - 86 * mm]),
        ("callout", "Design of this implementation",
         "A certificate is only meaningful relative to whoever signed it, so the program builds a "
         "miniature CA first: a self-signed Root CA (valid 10 years), then three certificates issued "
         "by it — one valid, one expired (dated 400 days back), one to be revoked — plus the task's "
         "own self-signed certificate with CN = Muhammad Fezan. Every certificate is audited four "
         "ways, and one byte of one certificate is flipped to show the signature check catch it."),
        ("pagebreak",),

        ("h1", "3. STEP 1 — the trust anchor (self-signed Root CA)"),
        ("p", "The CA is a 2048-bit RSA self-signed certificate with BasicConstraints ca=True and a "
              "10-year window. It is the root every later check chains back to."),
        ("term", "Output — the Root CA is built and self-verifies", CMD,
         section(out, "STEP 1 — Build the trust anchor")),

        ("h1", "4. STEP 2 — the task's self-signed certificate"),
        ("p", "Exactly what the task sheet asks: an RSA key pair, then an X.509 certificate that "
              "signs itself — issuer and subject identical — with CN = Muhammad Fezan, valid one "
              "year. Its signature verifies against its own public key, which is the definition of "
              "self-signed."),
        ("term", "Output — the self-signed certificate with the author's CN", CMD,
         section(out, "STEP 2 — Task requirement")),

        ("h1", "5. STEP 3 — three certificates: valid, expired, revoked"),
        ("p", "The CA issues three certificates for the same identity, differing only in dates and "
              "serials. The expired one was issued 400 days ago with a 365-day lifetime, so it "
              "expired 35 days ago — its signature is still mathematically valid, but it is outside "
              "its window, which is a separate failure mode."),
        ("term", "Output — valid, expired and revoked certificates issued", CMD,
         section(out, "STEP 3 — Issue three")),

        ("h1", "6. STEP 4 — the Certificate Revocation List"),
        ("p", "The CRL is itself a signed object: the CA signs the list of revoked serial numbers, "
              "with a last_update and a next_update (30 days). The revoked entry carries a reason — "
              "key_compromise. Both the library's signature check and a manual check over "
              "tbs_certlist_bytes are run."),
        ("term", "Output — the CRL lists the revoked serial, signature valid", CMD,
         section(out, "STEP 4 — Build a Certificate")),

        ("h1", "7. STEP 5 — the four-way audit"),
        ("p", "Every certificate is checked by signature, validity window, chain and CRL status, and "
              "an overall verdict is derived: TRUSTED only if signature passes, the window is open "
              "and the CRL is clean; REVOKED and EXPIRED otherwise."),
        ("term", "Output — the audit matrix: TRUSTED, EXPIRED and REVOKED in one table", CMD,
         section(out, "STEP 5 — Audit every certificate")),

        ("h1", "8. STEP 6 — tampering: one flipped byte"),
        ("p", "A byte inside the certificate body is flipped. Most positions break the ASN.1 "
              "structure before any signature check, so the program scans backwards for a flip that "
              "still parses — the signature value is the last field, so a flipped byte there parses "
              "fine and fails verification. That is the separation the step is meant to show: "
              "parsing is not verifying."),
        ("term", "Output — the tampered certificate parses but its signature is REJECTED", CMD,
         section(out, "STEP 6 — Tampering")),

        ("h1", "9. STEP 7 — loading the saved files back"),
        ("p", "Everything is written to artifacts/ as PEM and loaded back from disk — the "
              "certificate, the CA certificate and the CRL all re-verify from their files."),
        ("term", "Output — the PEM files round-trip from disk", CMD,
         section(out, "STEP 7 — Load the saved files")),

        ("h1", "10. Result summary"),
        ("table", ["Certificate", "Signature", "Window", "CRL", "Overall"],
         [["Root CA (self-signed)", "PASS", "in window", "clean", "TRUSTED"],
          ["Self-signed (task req.)", "PASS", "in window", "clean", "TRUSTED"],
          ["Valid user cert", "PASS", "in window", "clean", "TRUSTED"],
          ["Expired user cert", "PASS", "out of window", "clean", "EXPIRED"],
          ["Revoked user cert", "PASS", "in window", "revoked", "REVOKED"],
          ["Tampered cert", "FAIL", "—", "—", "UNTRUSTED"]],
         [52 * mm, 24 * mm, 34 * mm, 24 * mm, CW - 134 * mm]),

        ("h1", "11. Viva questions"),
        ("h2", "Q. The expired certificate's signature verifies — why is it still rejected?"),
        ("p", "Because signature and validity are independent claims. The signature says \"the CA "
              "issued this\"; the window says \"the CA vouches for it only until 35 days ago\". "
              "Trust is the conjunction: a mathematically valid signature outside its window is "
              "still untrustworthy, which is why the audit prints EXPIRED, not TRUSTED."),
        ("h2", "Q. Why revoke via a CRL instead of just deleting the certificate?"),
        ("p", "Because the CA cannot un-issue what the world already copied. Revocation is a public "
              "statement — a signed, dated list every verifier can download — that a specific serial "
              "number must not be trusted even though its signature remains valid. The next_update "
              "field tells verifiers when to re-check."),
        ("h2", "Q. What is the difference between the self-signed certificate and the CA?"),
        ("p", "Structure: none — both sign themselves. Function: everything. The CA carries "
              "ca=True in BasicConstraints and is <i>trusted</i> (loaded into the trust store); the "
              "user's self-signed certificate proves nothing except that its own key made it. A "
              "self-signed certificate is an assertion; a CA-issued one is a vouched assertion."),
        ("h2", "Q. Where does the browser fit in this picture?"),
        ("p", "The browser is the validator: it holds the root store (our Root CA equivalent), "
              "walks the chain the server presents, checks every signature and window, and queries "
              "revocation (CRL/OCSP). HTTPS works because this exact four-check audit passes for "
              "the server's certificate — and fails visibly for a tampered one, as Step 6 showed."),

        ("h1", "12. Conclusion"),
        ("p", "The full certificate lifecycle ran end to end: a trust anchor was built, the task's "
              "self-signed certificate was generated with the author's name, the CA issued valid, "
              "expired and revoked certificates, the CRL caught the revoked serial, the audit "
              "matrix produced TRUSTED / EXPIRED / REVOKED verdicts for the right reasons, and a "
              "single flipped byte was caught by the signature check. Validation is a conjunction "
              "of four independent checks — and every one of them is necessary."),

        ("pagebreak",),
        ("h1", "Appendix A — Complete source listing"),
        ("cap", "Fall-23-BSCS-466_Lab13_certificates.py"),
        ("code", code),
        ("h1", "Appendix B — Complete console output"),
        ("termchunks", "Appendix — complete console output", CMD, out),
    ]


# ===================================================================== LAB 14
def lab14_blocks(sol_dir):
    CMD = "python3 Fall-23-BSCS-466_Lab14_pki.py"
    code = read(os.path.join(sol_dir, "Fall-23-BSCS-466_Lab14_pki.py"))
    out = read(os.path.join(sol_dir, "Fall-23-BSCS-466_Lab14_output.txt"))
    return [
        ("h1", "1. Objective"),
        ("p", "To implement a basic Public-Key Infrastructure flow in Python: generate an RSA key "
              "pair, build a Certificate Signing Request (CSR) carrying country, organization and "
              "common name, have a CA issue an X.509 certificate <i>from</i> that CSR, build a "
              "self-signed certificate for comparison, validate certificates by signature and "
              "validity period, revoke through a CRL, and detect revoked and invalid certificates."),

        ("h1", "2. Background: the request flow is the PKI"),
        ("p", "Lab 13 built certificates directly. This lab walks the flow real systems use, where "
              "the subject <b>never signs its own certificate</b>. The subject proves ownership of "
              "its private key by signing a CSR — identity plus public key — and the CA verifies "
              "that signature before issuing. The certificate's subject is copied from the CSR, so "
              "the CA certifies exactly the identity the requester proved:"),
        ("code", "1. subject:  key pair (sk, pk)  +  identity (C, ST, L, O, CN)\n"
                 "2. CSR:      sign( identity || pk ) with sk    -> proves sk ownership\n"
                 "3. CA:       verifies CSR signature\n"
                 "4. CA:       issues  sign( subject=identity, issuer=CA, pk )\n"
                 "5. anyone:   verifies the certificate against the CA's public key"),
        ("p", "The CA's signature is what turns a self-asserted identity into a vouched one. "
              "Validation, revocation and the failure modes (expired, untrusted issuer, tampered "
              "bytes, revoked serial) are the same four checks as any PKI — this lab exercises each "
              "one against a real CA it builds first."),
        ("pagebreak",),

        ("h1", "3. STEP 1 — the Root CA"),
        ("p", "The trust anchor: a 2048-bit RSA self-signed certificate with ca=True and a ten-year "
              "window. Everything the CA later signs chains back to this key."),
        ("term", "Output — Root CA built, self-signed, signature verified", CMD,
         section(out, "STEP 1 — the Root CA")),

        ("h1", "4. STEP 2 — user key pair and the CSR"),
        ("p", "The subject generates its key pair and packs identity + public key into a CSR signed "
              "with the private key. The printed signature check is the proof-of-possession step: "
              "the CA (and this program) verifies it before the request is honoured. The identity "
              "fields come straight off the task sheet — C=PK, ST=Punjab, L=Lahore, "
              "O=Lahore Garrison University, CN=Muhammad Fezan."),
        ("term", "Output — CSR with the full distinguished name, signature verified", CMD,
         section(out, "STEP 2 — user key pair")),

        ("h1", "5. STEP 3 — the CA issues the certificate from the CSR"),
        ("p", "The CA builds the certificate with subject = the CSR's subject, issuer = the CA, and "
              "the CSR's public key — then signs with its own private key. Nobody retypes the "
              "identity; the CA certifies the exact binding the requester signed for."),
        ("term", "Output — subject taken from the CSR, issuer the CA, signature VERIFIED", CMD,
         section(out, "STEP 3 — the CA verifies")),

        ("h1", "6. STEP 4 — the task's self-signed certificate"),
        ("p", "For comparison, the same identity self-signs: issuer == subject, its own key vouches "
              "for it. The signature verifies, but as Lab 13 argued, a self-signed certificate is an "
              "assertion — only the CA-issued one carries a vouch."),
        ("term", "Output — the self-signed certificate, signature verified by its own key", CMD,
         section(out, "STEP 4 — the task's self-signed")),

        ("h1", "7. STEP 5 — validation: signature + validity period"),
        ("p", "The CA-issued certificate, the self-signed one and the Root CA are each checked by "
              "signature over tbs_certificate_bytes and by validity window. All three verdicts are "
              "VALID — each for a different reason (CA chain, own key, trust anchor)."),
        ("term", "Output — the validation matrix: all three VALID", CMD,
         section(out, "STEP 5 — validate the certificates")),

        ("h1", "8. STEP 6 — the CRL and revocation"),
        ("p", "The CA revokes the user certificate (reason: key_compromise) through a signed CRL. "
              "The serial lookup then separates the revoked certificate from the self-signed one — "
              "same identity, different serials, opposite verdicts."),
        ("term", "Output — revoked serial found, clean serial passes", CMD,
         section(out, "STEP 6 — Certificate Revocation")),

        ("h1", "9. STEP 7 — invalid certificates: expired, rogue, tampered, revoked"),
        ("p", "Four failure modes, four rejections. An expired certificate (signature still valid, "
              "window closed). A rogue certificate signed by an unknown CA (signature fails against "
              "the trusted CA). A certificate with one flipped byte that still parses (signature "
              "fails). And the revoked serial from the CRL. Parsing is not verifying — only the "
              "full check chain decides."),
        ("term", "Output — expired, rogue, tampered and revoked all REJECTED", CMD,
         section(out, "STEP 7 — invalid certificates")),

        ("h1", "10. Result summary"),
        ("table", ["Check", "Observed", "Verdict"],
         [["CSR built, signature verified", "CN=Muhammad Fezan, 2048-bit RSA", "pass"],
          ["CA-issued certificate from CSR", "signature VERIFIED, in window", "VALID"],
          ["Self-signed certificate", "own key verifies it", "VALID"],
          ["Root CA", "trust anchor, self-signed", "VALID"],
          ["CRL revocation", "user cert serial REVOKED, self-signed clean", "pass"],
          ["Expired certificate", "window closed", "REJECTED"],
          ["Rogue issuer", "signature FAIL vs trusted CA", "REJECTED"],
          ["Tampered certificate", "parses, signature FAIL", "REJECTED"]],
         [62 * mm, CW - 62 * mm - 22 * mm, 22 * mm]),

        ("h1", "11. Viva questions"),
        ("h2", "Q. What does signing the CSR actually prove?"),
        ("p", "That the requester holds the private key matching the public key in the request. "
              "Without that check anyone could request a certificate for someone else's identity "
              "and key. The CSR signature is the proof-of-possession step, and the CA verifies it "
              "before issuing — Step 3 only happens because Step 2's check passed."),
        ("h2", "Q. Why copy the subject from the CSR instead of retyping it?"),
        ("p", "Because the CSR signature covers the subject fields. The CA certifies the exact "
              "byte-level identity the requester signed; retyping it would risk certifying a "
              "different identity than the one whose key was proven. The subject in the issued "
              "certificate is the verified one, field for field."),
        ("h2", "Q. The self-signed certificate also has a valid signature — is it equally trustworthy?"),
        ("p", "No. Trust is a chain to an anchor, not a local property. The self-signed certificate "
              "asserts its own identity; the CA-issued one is vouched by a key the validator already "
              "trusts. Same signature mechanics, opposite epistemics — which is exactly why Step 5 "
              "shows them in one table and Step 7 shows what an <i>untrusted</i> issuer does."),
        ("h2", "Q. Where does revocation fit the flow?"),
        ("p", "After issuance. The CA cannot take back the bytes it published, so it publishes a "
              "signed, dated statement — the CRL — that a serial must not be trusted. Verifiers "
              "check it as a fourth independent condition; the revoked certificate's signature "
              "still verifies, and it is still rejected."),

        ("h1", "12. Conclusion"),
        ("p", "The request flow ran end to end: a CSR proved key ownership, the CA verified it and "
              "issued a certificate whose subject came straight from the request, the self-signed "
              "alternative was built for comparison, validation passed on signature and window, the "
              "CRL caught the revoked serial, and all three invalid cases — expired, rogue issuer, "
              "tampered bytes — were rejected. The PKI lesson is the flow itself: identity is "
              "self-asserted in the CSR, and the CA's signature is what makes the rest of the "
              "world believe it."),

        ("pagebreak",),
        ("h1", "Appendix A — Complete source listing"),
        ("cap", "Fall-23-BSCS-466_Lab14_pki.py"),
        ("code", code),
        ("h1", "Appendix B — Complete console output"),
        ("termchunks", "Appendix — complete console output", CMD, out),
    ]


if __name__ == "__main__":
    build(12, dict(
        out=os.path.join(BASE, "LAB 12", "Information_Security_Assignment_03_ECC.pdf"),
        doc_title="Information Security Lab - Assignment 03 (ECC)",
        lab_no_str="Assignment 03",
        cover_title="Elliptic Curve Cryptography — Point Arithmetic and ECDSA from Scratch",
        subtitle="The group law implemented by hand over F_751, ECDSA signing and verification, "
                 "and the composite-order trap that breaks the textbook assumptions.",
        context="Assignment # 3 — Elliptic Curve Cryptography (the Lab 12 task sheet, "
                "submitted as Assignment 3)",
        head="Information Security Lab  |  Assignment 03  -  Elliptic Curves & ECDSA",
        blocks=lab12_blocks,
    ))
    build(13, dict(
        out=os.path.join(BASE, "LAB 13", "Information_Security_Lab_Manual_13.pdf"),
        doc_title="Information Security Lab Manual 13",
        lab_no_str="13",
        cover_title="Digital Signatures — X.509 Certificate Generation, Validation and Revocation",
        subtitle="A miniature CA, the author's self-signed certificate, a four-way audit of valid, "
                 "expired and revoked certificates, and the one-flipped-byte tamper test.",
        context="Lab Manual # 13 — Digital Signatures: certificates (Week 13 task sheet)",
        head="Information Security Lab  |  Lab Manual 13  -  X.509 Certificates & CRL",
        blocks=lab13_blocks,
    ))
    build(14, dict(
        out=os.path.join(BASE, "LAB 14", "Information_Security_Lab_Manual_14.pdf"),
        doc_title="Information Security Lab Manual 14",
        lab_no_str="14",
        cover_title="Public-Key Infrastructure — CSR, Certificate Issuance, Validation and Revocation",
        subtitle="The request flow end to end: a CSR proves key ownership, the CA issues from it, "
                 "validation passes, and expired, rogue, tampered and revoked certificates fail.",
        context="Lab Manual # 14 — Public-Key Certificates / PKI (Week 14 task sheet)",
        head="Information Security Lab  |  Lab Manual 14  -  PKI: CSR to Revocation",
        blocks=lab14_blocks,
    ))
    _dump_manifest()
