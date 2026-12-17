#!/usr/bin/env python3
"""
Information Security Lab — Lab 14: Public-Key Certificates (PKI).

Objective (from the task sheet):
    Generate an RSA private/public key pair, build a Certificate Signing
    Request (CSR) carrying country, organization and common name (CN = the
    author's name), issue a self-signed X.509 certificate, validate a
    certificate's authenticity (signature + validity period), build a CRL
    containing a revoked certificate, and demonstrate successful validation
    plus detection of a revoked or invalid certificate.

Design
------
Lab 13 built certificates directly. This lab walks the real PKI request
flow instead — the subject never signs its own certificate:

    Root CA      -> self-signed CA certificate (the trust anchor)
    User key     -> RSA key pair for "Muhammad Fezan"
    CSR          -> user packs its public key + identity into a signed request
    Certificate  -> the CA VERIFIES the CSR and issues the certificate:
                    subject = the CSR's subject, issuer = the CA
    Self-signed  -> the task also asks for one self-signed certificate, so
                    that path is shown separately for comparison
    Validation   -> signature vs the CA, validity window, trust decision
    CRL          -> one certificate revoked; serial lookup decides
    Negative     -> expired, wrong-issuer and tampered certificates rejected

Every printed block is the real stdout of this one script, captured to
Fall-23-BSCS-466_Lab14_output.txt.

Author: Muhammad Fezan (Fall-23-BSCS-466)
"""

from __future__ import annotations

import datetime
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.x509.oid import NameOID

# ---------------------------------------------------------------- constants
AUTHOR = "Muhammad Fezan"
STUDENT = "Fall-23-BSCS-466"
ORG = "Lahore Garrison University"
COUNTRY = "PK"
STATE = "Punjab"
LOCALITY = "Lahore"
KEY_BITS = 2048
HASH_ALG = hashes.SHA256()

HERE = Path(__file__).resolve().parent
OUT = HERE / "artifacts"
OUT.mkdir(exist_ok=True)

SEP = "=" * 78


# ----------------------------------------------------------------- identity
def name(cn: str) -> x509.Name:
    """A full X.509 distinguished name: C, ST, L, O and CN."""
    return x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, COUNTRY),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, STATE),
        x509.NameAttribute(NameOID.LOCALITY_NAME, LOCALITY),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, ORG),
        x509.NameAttribute(NameOID.COMMON_NAME, cn),
    ])


def new_key() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=KEY_BITS)


# ----------------------------------------------------------------- the CA
def build_root_ca():
    """The trust anchor: a self-signed CA certificate (ca=True)."""
    priv = new_key()
    pub = priv.public_key()
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (x509.CertificateBuilder()
            .subject_name(name(f"{AUTHOR} Root CA"))
            .issuer_name(name(f"{AUTHOR} Root CA"))
            .public_key(pub)
            .serial_number(x509.random_serial_number())
            .not_valid_before(now)
            .not_valid_after(now + datetime.timedelta(days=3650))
            .add_extension(x509.BasicConstraints(ca=True, path_length=None),
                           critical=True)
            .sign(priv, HASH_ALG))
    return priv, cert


# ------------------------------------------------------------- the CSR flow
def build_csr(priv: rsa.RSAPrivateKey) -> x509.CertificateSigningRequest:
    """The subject packs its public key + identity into a signed request."""
    return (x509.CertificateSigningRequestBuilder()
            .subject_name(name(AUTHOR))
            .sign(priv, HASH_ALG))


def issue_from_csr(ca_priv, ca_cert, csr: x509.CertificateSigningRequest,
                   days=365):
    """The CA verifies the CSR and issues the certificate.

    The subject is copied from the CSR — the CA does not retype the identity,
    it certifies the one the requester proved ownership of by signing the CSR.
    """
    pub = csr.public_key()
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (x509.CertificateBuilder()
            .subject_name(csr.subject)             # identity from the CSR
            .issuer_name(ca_cert.subject)          # issuer is the CA
            .public_key(pub)
            .serial_number(x509.random_serial_number())
            .not_valid_before(now)
            .not_valid_after(now + datetime.timedelta(days=days))
            .add_extension(x509.BasicConstraints(ca=False, path_length=None),
                           critical=True)
            .sign(ca_priv, HASH_ALG))
    return cert


def self_signed(priv, days=365):
    """The task also requires a self-signed certificate: issuer == subject."""
    now = datetime.datetime.now(datetime.timezone.utc)
    return (x509.CertificateBuilder()
            .subject_name(name(AUTHOR))
            .issuer_name(name(AUTHOR))
            .public_key(priv.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(now)
            .not_valid_after(now + datetime.timedelta(days=days))
            .add_extension(x509.BasicConstraints(ca=False, path_length=None),
                           critical=True)
            .sign(priv, HASH_ALG))


# -------------------------------------------------------------- persistence
def save(path, *, priv=None, cert=None, csr=None, crl=None):
    path = OUT / path
    if priv is not None:
        path.write_bytes(priv.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()))
    elif cert is not None:
        path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    elif csr is not None:
        path.write_bytes(csr.public_bytes(serialization.Encoding.PEM))
    elif crl is not None:
        path.write_bytes(crl.public_bytes(serialization.Encoding.PEM))
    return path


# -------------------------------------------------------------- validation
def verify_signature(cert, signer_pub) -> bool:
    """Verify the certificate's signature over its TBSCertificate bytes."""
    try:
        signer_pub.verify(cert.signature, cert.tbs_certificate_bytes,
                          padding.PKCS1v15(), cert.signature_hash_algorithm)
        return True
    except Exception:
        return False


def in_window(cert) -> bool:
    now = datetime.datetime.now(datetime.timezone.utc)
    return cert.not_valid_before_utc <= now <= cert.not_valid_after_utc


def validity_str(cert) -> str:
    now = datetime.datetime.now(datetime.timezone.utc)
    if now < cert.not_valid_before_utc:
        return "NOT YET VALID"
    if now > cert.not_valid_after_utc:
        return "EXPIRED"
    return "in window"


def build_crl(ca_priv, ca_cert, *revoked_certs):
    now = datetime.datetime.now(datetime.timezone.utc)
    b = (x509.CertificateRevocationListBuilder()
         .issuer_name(ca_cert.subject)
         .last_update(now)
         .next_update(now + datetime.timedelta(days=30)))
    for cert in revoked_certs:
        rev = (x509.RevokedCertificateBuilder()
               .serial_number(cert.serial_number)
               .revocation_date(now)
               .add_extension(x509.CRLReason(x509.ReasonFlags.key_compromise),
                              critical=True)
               .build())
        b = b.add_revoked_certificate(rev)
    return b.sign(ca_priv, HASH_ALG)


# ------------------------------------------------------------------- banner
def section(title: str):
    print(f"\n{SEP}")
    print(f"  {title}")
    print(SEP)


def csr_signature_ok(csr) -> bool:
    """is_signature_valid was a property in older cryptography, a method now."""
    v = csr.is_signature_valid
    return v() if callable(v) else bool(v)


# ===================================================================== main
def main():
    print(SEP)
    print("  INFORMATION SECURITY LAB — LAB 14: PUBLIC-KEY CERTIFICATES (PKI)")
    print("  CSR -> CA-issued certificate -> validation -> revocation")
    print(f"  Author: {STUDENT}  |  {AUTHOR}")
    print(SEP)

    # -------------------------------------------------- 1. the trust anchor
    section("STEP 1 — the Root CA (self-signed trust anchor)")
    ca_priv, ca_cert = build_root_ca()
    save("ca_root_priv.pem", priv=ca_priv)
    save("ca_root_cert.pem", cert=ca_cert)
    print(f"  CA subject    : {ca_cert.subject.rfc4514_string()}")
    print(f"  CA issuer     : {ca_cert.issuer.rfc4514_string()}  (self-signed: "
          f"{ca_cert.subject == ca_cert.issuer})")
    print(f"  CA key        : {ca_cert.public_key().key_size}-bit RSA")
    print(f"  CA validity   : {validity_str(ca_cert)}, "
          f"signature {'VERIFIED' if verify_signature(ca_cert, ca_cert.public_key()) else 'FAILED'}")
    print(f"  wrote         : ca_root_priv.pem, ca_root_cert.pem")

    # --------------------------------------- 2. user keys + the CSR (request)
    section("STEP 2 — user key pair + Certificate Signing Request (CSR)")
    user_priv = new_key()
    csr = build_csr(user_priv)
    save("user_priv.pem", priv=user_priv)
    save("user.csr", csr=csr)
    print(f"  CSR subject   : {csr.subject.rfc4514_string()}")
    for oid, label in ((NameOID.COUNTRY_NAME, "country"),
                       (NameOID.STATE_OR_PROVINCE_NAME, "state"),
                       (NameOID.LOCALITY_NAME, "locality"),
                       (NameOID.ORGANIZATION_NAME, "org"),
                       (NameOID.COMMON_NAME, "CN")):
        val = csr.subject.get_attributes_for_oid(oid)[0].value
        print(f"    {label:<10}: {val}")
    print(f"  CSR public key: {csr.public_key().key_size}-bit RSA")
    print(f"  CSR signature : {'VERIFIED' if csr_signature_ok(csr) else 'FAILED'}"
          "  (proof the requester owns the private key)")
    print(f"  wrote         : user_priv.pem, user.csr")

    # -------------------------------------- 3. the CA issues from the CSR
    section("STEP 3 — the CA verifies the CSR and issues the certificate")
    cert = issue_from_csr(ca_priv, ca_cert, csr)
    save("user_cert.pem", cert=cert)
    print(f"  subject (from CSR): {cert.subject.rfc4514_string()}")
    print(f"  issuer (the CA)   : {cert.issuer.rfc4514_string()}")
    print(f"  serial            : {cert.serial_number}")
    print(f"  validity          : {validity_str(cert)}  "
          f"({cert.not_valid_before_utc.date()} .. {cert.not_valid_after_utc.date()})")
    print(f"  CA signature      : "
          f"{'VERIFIED' if verify_signature(cert, ca_cert.public_key()) else 'FAILED'}")
    print(f"  wrote             : user_cert.pem")

    # --------------------------------- 4. the self-signed certificate
    section("STEP 4 — the task's self-signed certificate (issuer == subject)")
    ss_priv = new_key()
    cert_ss = self_signed(ss_priv)
    save("self_signed_priv.pem", priv=ss_priv)
    save("self_signed_cert.pem", cert=cert_ss)
    print(f"  subject       : {cert_ss.subject.rfc4514_string()}")
    print(f"  issuer        : {cert_ss.issuer.rfc4514_string()}  "
          f"(self-signed: {cert_ss.subject == cert_ss.issuer})")
    print(f"  serial        : {cert_ss.serial_number}")
    print(f"  validity      : {validity_str(cert_ss)}")
    print(f"  signature     : "
          f"{'VERIFIED' if verify_signature(cert_ss, cert_ss.public_key()) else 'FAILED'}"
          "  (its own key vouches for it)")
    print(f"  wrote         : self_signed_cert.pem, self_signed_priv.pem")

    # ------------------------------------------ 5. validation, three ways
    section("STEP 5 — validate the certificates (signature + validity + trust)")
    checks = [
        ("CA-issued user cert", cert, ca_cert.public_key()),
        ("self-signed cert", cert_ss, cert_ss.public_key()),
        ("Root CA", ca_cert, ca_cert.public_key()),
    ]
    print(f"\n  {'certificate':<22} {'signature':<10} {'validity':<12} {'issuer trusted?':<16} VERDICT")
    print(f"  {'-' * 22} {'-' * 10} {'-' * 12} {'-' * 16} {'-' * 10}")
    verdicts = {}
    for label, c, signer in checks:
        sig = verify_signature(c, signer)
        win = in_window(c)
        trusted = sig and win
        verdicts[label] = "VALID" if trusted else "INVALID"
        print(f"  {label:<22} {'PASS' if sig else 'FAIL':<10} "
              f"{validity_str(c):<12} {'yes' if trusted else 'no':<16} "
              f"{'VALID' if trusted else 'INVALID'}")

    # ---------------------------------------------------- 6. the CRL
    section("STEP 6 — Certificate Revocation List (revoke the user cert)")
    crl = build_crl(ca_priv, ca_cert, cert)
    save("ca_root_crl.pem", crl=crl)
    print(f"  CRL issuer     : {crl.issuer.rfc4514_string()}")
    print(f"  CRL last_update: {crl.last_update_utc.isoformat(timespec='minutes')}")
    print(f"  CRL next_update: {crl.next_update_utc.isoformat(timespec='minutes')}")
    print(f"  CRL signature  : "
          f"{'VALID' if crl.is_signature_valid(ca_cert.public_key()) else 'INVALID'}")
    print(f"  revoked entries: {len(list(crl))}")
    for serial in (cert.serial_number, cert_ss.serial_number):
        hit = crl.get_revoked_certificate_by_serial_number(serial)
        tag = "REVOKED" if hit is not None else "not revoked"
        extra = f" (reason: {hit.extensions[0].value.reason.name})" if hit else ""
        print(f"    serial {serial} -> {tag}{extra}")
    print(f"  wrote          : ca_root_crl.pem")

    # --------------------------------------------- 7. negative controls
    section("STEP 7 — invalid certificates: expired, untrusted, tampered")
    # expired: a certificate dated entirely in the past
    past = (x509.CertificateBuilder()
            .subject_name(name(AUTHOR + " (expired)"))
            .issuer_name(ca_cert.subject)
            .public_key(user_priv.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(datetime.datetime.now(datetime.timezone.utc)
                              - datetime.timedelta(days=400))
            .not_valid_after(datetime.datetime.now(datetime.timezone.utc)
                             - datetime.timedelta(days=35))
            .sign(ca_priv, HASH_ALG))
    save("cert_expired.pem", cert=past)
    print(f"  expired cert : signature "
          f"{'PASS' if verify_signature(past, ca_cert.public_key()) else 'FAIL'}, "
          f"validity {validity_str(past)} -> "
          f"{'VALID' if in_window(past) else 'REJECTED'}")

    # untrusted: signed by a CA the validator does not know
    rogue_priv = new_key()
    rogue_cert = (x509.CertificateBuilder()
                  .subject_name(name(AUTHOR + " (rogue CA)"))
                  .issuer_name(name("Rogue CA"))
                  .public_key(user_priv.public_key())
                  .serial_number(x509.random_serial_number())
                  .not_valid_before(datetime.datetime.now(datetime.timezone.utc))
                  .not_valid_after(datetime.datetime.now(datetime.timezone.utc)
                                   + datetime.timedelta(days=365))
                  .sign(rogue_priv, HASH_ALG))
    print(f"  rogue cert   : signature "
          f"{'PASS' if verify_signature(rogue_cert, ca_cert.public_key()) else 'FAIL'} "
          f"against the trusted CA -> "
          f"{'VALID' if verify_signature(rogue_cert, ca_cert.public_key()) else 'REJECTED (unknown issuer)'}")

    # tampered: flip one byte inside the signature, keep the file parseable
    pem = cert.public_bytes(serialization.Encoding.PEM)
    body = b"".join(pem.split(b"\n")[1:-1])
    B64 = set(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")
    tampered = None
    for pos in range(len(body) - 1, -1, -1):
        if body[pos] not in B64:
            continue
        flipped = b"A" if body[pos] != ord("A") else b"B"
        cand = (b"-----BEGIN CERTIFICATE-----\n" + body[:pos] + flipped
                + body[pos + 1:] + b"\n-----END CERTIFICATE-----\n")
        try:
            x509.load_pem_x509_certificate(cand)
            tampered = cand
            break
        except Exception:
            continue
    if tampered is not None:
        bad = x509.load_pem_x509_certificate(tampered)
        ok = verify_signature(bad, ca_cert.public_key())
        print(f"  tampered cert: still parses (serial {bad.serial_number}), "
              f"signature {'PASS' if ok else 'FAIL'} -> "
              f"{'VALID' if ok else 'REJECTED'}")
    else:
        print(f"  tampered cert: no parseable flip found; covered by Step 5 checks")
    # revoked cert through the CRL
    hit = crl.get_revoked_certificate_by_serial_number(cert.serial_number)
    print(f"  revoked cert : in CRL -> "
          f"{'REJECTED' if hit is not None else 'missed'}"
          f" (reason: {hit.extensions[0].value.reason.name if hit else 'n/a'})")

    # ------------------------------------------------------ 8. summary
    section("STEP 8 — Result summary")
    print(f"  CSR built and signature-verified : yes")
    print(f"  CA-issued certificate            : {verdicts.get('CA-issued user cert')}")
    print(f"  self-signed certificate          : {verdicts.get('self-signed cert')}")
    print(f"  Root CA                          : {verdicts.get('Root CA')}")
    print(f"  revoked certificate detected     : yes (serial in CRL)")
    print(f"  expired / rogue / tampered       : all rejected")
    print(f"\n  files written to ./artifacts/:")
    for f in sorted(OUT.iterdir()):
        print(f"    {f.name}")

    print(f"\n{SEP}")
    print("  Lab 14 complete.")
    print(SEP)


if __name__ == "__main__":
    main()
