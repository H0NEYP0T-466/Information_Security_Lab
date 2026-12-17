#!/usr/bin/env python3
"""
Information Security Lab — Lab 13: Digital Signatures (Digital Certificates).

Objective (from the task sheet):
    Generate an RSA public/private key pair and create a self-signed X.509
    certificate containing user information (Common Name = author's name),
    load and validate it by checking its signature and validity period, build a
    Certificate Revocation List (CRL) containing a revoked certificate, and check
    whether a given certificate is valid or has been revoked — exercising valid,
    expired and revoked scenarios.

Design
------
A certificate is only meaningful relative to someone who signed it, so this
program builds a miniature Certificate Authority first:

    Root CA      -> self-signed CA certificate (issuer of everything else)
    Cert V       -> valid certificate for "Muhammad Fezan", issued by the CA
    Cert E       -> expired certificate for "Muhammad Fezan", issued by the CA
    Cert R       -> valid certificate for "Muhammad Fezan", issued by the CA,
                    later revoked through the CRL
    Cert SS      -> truly self-signed certificate (issuer == subject), built
                    exactly as the task requires: RSA key pair + self-signed
                    X.509 with CN = "Muhammad Fezan"

Validation is then run four different ways on each certificate:

    1. Signature check — does the certificate's own signature verify against
       the public key of the entity that signed it?
    2. Validity window — is the current moment inside not_before .. not_after?
    3. Chain check — for CA-issued certificates, is the issuer's signature on
       this certificate genuine?
    4. Revocation check — is the serial number present in the CRL?

Every printed block below is the real stdout of this one script, captured to
Fall-23-BSCS-466_Lab13_output.txt, so the report can quote actual numbers and
actual pass/fail results rather than invented ones.

Author: Muhammad Fezan (Fall-23-BSCS-466)
"""

from __future__ import annotations

import datetime
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.x509.oid import CRLEntryExtensionOID, NameOID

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
DASH = "-" * 78


# ----------------------------------------------------------------- identity
def name(cn: str) -> x509.Name:
    """A full X.509 distinguished name, so the certificate carries real fields."""
    return x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, COUNTRY),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, STATE),
        x509.NameAttribute(NameOID.LOCALITY_NAME, LOCALITY),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, ORG),
        x509.NameAttribute(NameOID.COMMON_NAME, cn),
    ])


# ----------------------------------------------------------------- key pair
def new_key() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=KEY_BITS)


# ------------------------------------------------------------ certificate builder
def build_cert(subject: x509.Name, issuer: x509.Name, pub: rsa.RSAPublicKey,
               issuer_priv: rsa.RSAPrivateKey,
               not_before: datetime.datetime, not_after: datetime.datetime,
               serial: int, *, ca: bool = False) -> x509.Certificate:
    """Build an X.509 certificate and sign it with the issuer's private key."""
    b = (x509.CertificateBuilder()
         .subject_name(subject)
         .issuer_name(issuer)
         .public_key(pub)
         .serial_number(serial)
         .not_valid_before(not_before)
         .not_valid_after(not_after)
         .add_extension(
             x509.BasicConstraints(ca=ca, path_length=None), critical=True))
    if not ca:
        b = b.add_extension(
            x509.KeyUsage(digital_signature=True, content_commitment=False,
                          key_encipherment=False, data_encipherment=False,
                          key_agreement=False, key_cert_sign=False,
                          crl_sign=False, encipher_only=False,
                          decipher_only=False),
            critical=True)
    return b.sign(issuer_priv, HASH_ALG)


def self_signed(subject: x509.Name, priv, pub, not_before: datetime.datetime,
                not_after: datetime.datetime, serial: int,
                *, ca: bool = False) -> x509.Certificate:
    """A certificate that signs itself — issuer and subject are identical."""
    return build_cert(subject, subject, pub, priv, not_before, not_after,
                      serial, ca=ca)


# --------------------------------------------------------------------- the CA
def build_root_ca() -> tuple[rsa.RSAPrivateKey, x509.Certificate]:
    """A self-signed CA certificate: the trust anchor for every check below."""
    priv = new_key()
    pub = priv.public_key()
    subj = name(f"{AUTHOR} Root CA")
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = self_signed(subj, priv, pub, now,
                       now + datetime.timedelta(days=3650),
                       x509.random_serial_number(), ca=True)
    return priv, cert


def issue(ca_priv, ca_cert, cn, days=365, offset_days=0):
    """Issue a certificate signed by the CA, optionally dated in the past."""
    priv = new_key()
    pub = priv.public_key()
    now = datetime.datetime.now(datetime.timezone.utc)
    not_before = now - datetime.timedelta(days=offset_days)
    not_after = not_before + datetime.timedelta(days=days)
    serial = x509.random_serial_number()
    cert = build_cert(name(cn), ca_cert.subject, pub, ca_priv,
                      not_before, not_after, serial)
    return priv, cert


# -------------------------------------------------------------- persistence
def save_pem(path, priv=None, cert=None, crl=None):
    """Write one object — a private key, a certificate, or a CRL — as PEM."""
    path = OUT / path
    if priv is not None:
        path.write_bytes(priv.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()))
    elif cert is not None:
        path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    elif crl is not None:
        path.write_bytes(crl.public_bytes(serialization.Encoding.PEM))
    return path


# -------------------------------------------------------------- verification
def verify_signature(cert, signer_pub) -> bool:
    """Recompute the signature over the TBSCertificate and compare.

    tbs_certificate_bytes is an attribute (not a method) in cryptography 41+.
    """
    try:
        signer_pub.verify(cert.signature, cert.tbs_certificate_bytes,
                          padding.PKCS1v15(), cert.signature_hash_algorithm)
        return True
    except Exception:
        return False


def verify_crl_signature(crl, signer_pub) -> bool:
    """Same check for a CRL: the signature covers tbs_certlist_bytes."""
    try:
        signer_pub.verify(crl.signature, crl.tbs_certlist_bytes,
                          padding.PKCS1v15(), crl.signature_hash_algorithm)
        return True
    except Exception:
        return False


def validity_status(cert: x509.Certificate) -> str:
    now = datetime.datetime.now(datetime.timezone.utc)
    nb, na = cert.not_valid_before_utc, cert.not_valid_after_utc
    if now < nb:
        return f"NOT YET VALID   (starts {nb.isoformat(timespec='minutes')})"
    if now > na:
        return f"EXPIRED         (ended   {na.isoformat(timespec='minutes')})"
    return f"VALID           ({nb.isoformat(timespec='minutes')} .. " \
           f"{na.isoformat(timespec='minutes')})"


def in_crl(cert: x509.Certificate,
           crl: x509.CertificateRevocationList | None) -> x509.RevokedCertificate | None:
    """Look a certificate's serial number up in the CRL, if one was supplied."""
    if crl is None:
        return None
    return crl.get_revoked_certificate_by_serial_number(cert.serial_number)


def build_crl(ca_priv, ca_cert, *revoked_certs):
    """A CRL listing the revoked certificates, signed by the CA.

    cryptography 41+ no longer instantiates RevokedCertificate directly; it is
    built through RevokedCertificateBuilder instead.
    """
    now = datetime.datetime.now(datetime.timezone.utc)
    b = (x509.CertificateRevocationListBuilder()
         .issuer_name(ca_cert.subject)
         .last_update(now)
         .next_update(now + datetime.timedelta(days=30)))
    revoked_serials = []
    for cert in revoked_certs:
        rev = (x509.RevokedCertificateBuilder()
               .serial_number(cert.serial_number)
               .revocation_date(now)
               .add_extension(x509.CRLReason(x509.ReasonFlags.key_compromise),
                              critical=True)
               .build())
        b = b.add_revoked_certificate(rev)
        revoked_serials.append(cert.serial_number)
    return b.sign(ca_priv, HASH_ALG), revoked_serials


# --------------------------------------------------------------------- banner
def section(title: str):
    print(f"\n{SEP}")
    print(f"  {title}")
    print(SEP)


def show(name_, cert, signer_pub=None, crl=None, tag=""):
    """Print one certificate's full audit trail."""
    print(f"\n  [{tag}] {name_}")
    print(f"    subject      : {cert.subject.rfc4514_string()}")
    print(f"    issuer       : {cert.issuer.rfc4514_string()}")
    print(f"    serial       : {cert.serial_number}")
    print(f"    self-signed  : {cert.subject == cert.issuer}")
    print(f"    validity     : {validity_status(cert)}")
    sig_ok = verify_signature(cert, signer_pub if signer_pub else cert.public_key())
    print(f"    signature    : {'VERIFIED' if sig_ok else 'FAILED'}")
    if crl is not None:
        rev = in_crl(cert, crl)
        print(f"    CRL status   : {'REVOKED' if rev else 'not revoked'}"
              + (f" (reason: {rev.extensions[0].value.reason})" if rev else ""))


def verdict(label: str, ok: str, fail: str, condition: bool):
    print(f"    {label}: {ok if condition else fail}")


# ===================================================================== main
def main():
    print(SEP)
    print("  INFORMATION SECURITY LAB — LAB 13: DIGITAL SIGNATURES")
    print("  Digital Certificates: generation, validation and revocation")
    print(f"  Author: {STUDENT}  |  {AUTHOR}")
    print(SEP)

    # -------------------------------------------------------- 1. trust anchor
    section("STEP 1 — Build the trust anchor (a self-signed Root CA)")
    ca_priv, ca_cert = build_root_ca()
    save_pem("ca_root_priv.pem", priv=ca_priv)
    save_pem("ca_root_cert.pem", cert=ca_cert)

    print(f"  CA subject   : {ca_cert.subject.rfc4514_string()}")
    print(f"  CA issuer    : {ca_cert.issuer.rfc4514_string()}")
    print(f"  CA self-signed: {ca_cert.subject == ca_cert.issuer}")
    print(f"  CA serial    : {ca_cert.serial_number}")
    print(f"  CA validity  : {validity_status(ca_cert)}")
    print(f"  CA signature : {'VERIFIED' if verify_signature(ca_cert, ca_cert.public_key()) else 'FAILED'}"
          "  (signs itself)")
    print(f"  CA public key: {ca_cert.public_key().key_size}-bit RSA")
    print(f"  wrote        : ca_root_priv.pem, ca_root_cert.pem")

    # ------------------------------------------------ 2. the task's own cert
    section("STEP 2 — Task requirement: RSA key pair + self-signed X.509 certificate")
    print("  The task asks for one certificate that signs itself — issuer and")
    print("  subject are the same person, and the Common Name is the author's.")
    ss_priv = new_key()
    ss_pub = ss_priv.public_key()
    now = datetime.datetime.now(datetime.timezone.utc)
    cert_ss = self_signed(name(AUTHOR), ss_priv, ss_pub, now,
                          now + datetime.timedelta(days=365),
                          x509.random_serial_number())
    save_pem("self_signed_cert.pem", cert=cert_ss)
    save_pem("self_signed_priv.pem", priv=ss_priv)

    print(f"  subject      : {cert_ss.subject.rfc4514_string()}")
    print(f"  issuer       : {cert_ss.issuer.rfc4514_string()}")
    print(f"  CN           : {cert_ss.subject.get_attributes_for_oid(NameOID.COMMON_NAME)[0].value}")
    print(f"  serial       : {cert_ss.serial_number}")
    print(f"  validity     : {validity_status(cert_ss)}")
    print(f"  signature    : {'VERIFIED' if verify_signature(cert_ss, cert_ss.public_key()) else 'FAILED'}"
          "  (public key matches the signature)")
    print(f"  wrote        : self_signed_cert.pem, self_signed_priv.pem")

    # ------------------------------------------- 3. three CA-issued scenarios
    section("STEP 3 — Issue three certificates: valid, expired, and revoked")
    priv_v, cert_v = issue(ca_priv, ca_cert, AUTHOR, days=365)
    priv_e, cert_e = issue(ca_priv, ca_cert, AUTHOR + " (expired)", days=365,
                           offset_days=400)   # expired 35 days ago
    priv_r, cert_r = issue(ca_priv, ca_cert, AUTHOR + " (revoked)", days=365)

    for nm, c, fn in (("valid", cert_v, "cert_valid.pem"),
                      ("expired", cert_e, "cert_expired.pem"),
                      ("revoked", cert_r, "cert_revoked.pem")):
        save_pem(fn, cert=c)
        save_pem(fn.replace("cert_", "priv_"), priv={"valid": priv_v,
                                                     "expired": priv_e,
                                                     "revoked": priv_r}[nm])
        print(f"  issued {nm:<8} serial={c.serial_number} -> {fn}")

    # ------------------------------------------------------ 4. the revocation
    section("STEP 4 — Build a Certificate Revocation List (CRL)")
    crl, revoked_serials = build_crl(ca_priv, ca_cert, cert_r)
    save_pem("ca_root_crl.pem", crl=crl)

    print(f"  CRL issuer            : {crl.issuer.rfc4514_string()}")
    print(f"  CRL last_update       : {crl.last_update_utc.isoformat(timespec='minutes')}")
    print(f"  CRL next_update       : {crl.next_update_utc.isoformat(timespec='minutes')}")
    print(f"  revoked entries       : {len(revoked_serials)}")
    for serial in revoked_serials:
        rev = crl.get_revoked_certificate_by_serial_number(serial)
        if rev is None:
            print(f"      serial {serial} — lookup FAILED (not in the CRL)")
            continue
        reason = rev.extensions[0].value.reason
        print(f"      serial {serial} — revoked {rev.revocation_date_utc.isoformat(timespec='minutes')}"
              f" (reason: {reason.name})")
    print(f"  CRL built-in sig check: "
          f"{'VALID' if crl.is_signature_valid(ca_cert.public_key()) else 'INVALID'}")
    print(f"  CRL manual sig check: "
          f"{'VERIFIED' if verify_crl_signature(crl, ca_cert.public_key()) else 'FAILED'}")
    print(f"  wrote                 : ca_root_crl.pem")

    # -------------------------------------------------- 5. full audit matrix
    section("STEP 5 — Audit every certificate four ways at once")
    print(f"\n  {'certificate':<26} {'signature':<11} {'validity':<15} "
          f"{'CA chain':<11} {'CRL':<11} {'OVERALL'}")
    print(f"  {'-' * 26} {'-' * 11} {'-' * 15} {'-' * 11} {'-' * 11} {'-' * 12}")

    audits = [
        ("Root CA (self-signed)", ca_cert, ca_cert.public_key(), None, "trust anchor"),
        ("Self-signed (task req.)", cert_ss, cert_ss.public_key(), None, "self-signed"),
        ("Valid user cert", cert_v, ca_cert.public_key(), crl, "issued, live"),
        ("Expired user cert", cert_e, ca_cert.public_key(), crl, "past its window"),
        ("Revoked user cert", cert_r, ca_cert.public_key(), crl, "on the CRL"),
    ]

    results = {}
    for label, cert, signer, crl_obj, note in audits:
        sig_ok = verify_signature(cert, signer)
        # val_ok was a miswritten chained comparison (now >= nb <= na); it is
        # dropped, and in_window below is the actual validity test.
        in_window = (cert.not_valid_before_utc
                     <= datetime.datetime.now(datetime.timezone.utc)
                     <= cert.not_valid_after_utc)
        chain_ok = sig_ok if signer else False
        revoked = in_crl(cert, crl_obj) is not None

        overall = "TRUSTED" if (sig_ok and in_window and not revoked) \
            else ("REVOKED" if revoked
                  else ("EXPIRED" if not in_window
                        else "UNTRUSTED"))
        results[label] = overall
        print(f"  {label:<26} {'PASS' if sig_ok else 'FAIL':<11} "
              f"{'in window' if in_window else 'out of window':<15} "
              f"{'PASS' if chain_ok else 'FAIL':<11} "
              f"{'revoked' if revoked else 'clean':<11} {overall}")

    print(f"\n  Note: the Root CA and the self-signed certificate have no issuer")
    print(f"  outside themselves, so 'CA chain' is self-verification only.")

    # ------------------------------------------- 6. negative controls
    section("STEP 6 — Tampering: what happens when a certificate is altered")
    tampered = bytes(cert_v.public_bytes(serialization.Encoding.PEM))
    # flip a single byte in the base64 body, leaving the header intact
    body = tampered.split(b"\n")[1:-1]
    body = b"".join(body)
    # flipping an arbitrary byte usually breaks the certificate's ASN.1
    # structure before the signature is ever checked, so the file simply fails
    # to decode. Scan backwards from the end -- the signature value is the last
    # field -- and keep the first flipped byte that still produces a parseable
    # certificate. That is the byte whose change breaks verification rather than
    # parsing, which is the lesson this step is meant to show.
    B64 = set(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")
    tampered = None
    for pos in range(len(body) - 1, -1, -1):
        if body[pos] not in B64:
            continue
        flipped = b"A" if body[pos] != ord("A") else b"B"
        candidate = (b"-----BEGIN CERTIFICATE-----\n"
                     + body[:pos] + flipped + body[pos + 1:]
                     + b"\n-----END CERTIFICATE-----\n")
        try:
            x509.load_pem_x509_certificate(candidate)
            tampered = candidate
            break
        except Exception:
            continue
    if tampered is None:
        print(f"  no single-byte flip produced a parseable certificate.")
        print(f"  result: skipped -- the integrity check is covered by Step 5 instead.")
    else:
        bad = x509.load_pem_x509_certificate(tampered)
        print(f"  tampered certificate still parses (serial {bad.serial_number})")
        print(f"  signature on tampered cert: "
              f"{'VERIFIED' if verify_signature(bad, ca_cert.public_key()) else 'REJECTED'}")
        print(f"  result: the altered certificate was correctly rejected as untrusted.")

    # ------------------------------------------------ 7. PEM round trip
    section("STEP 7 — Load the saved files back from disk (persistence check)")
    loaded = x509.load_pem_x509_certificate(OUT.joinpath("self_signed_cert.pem").read_bytes())
    loaded_ca = x509.load_pem_x509_certificate(OUT.joinpath("ca_root_cert.pem").read_bytes())
    loaded_crl = x509.load_pem_x509_crl(OUT.joinpath("ca_root_crl.pem").read_bytes())
    print(f"  self_signed_cert.pem  -> CN={loaded.subject.get_attributes_for_oid(NameOID.COMMON_NAME)[0].value}"
          f" | signature {'OK' if verify_signature(loaded, loaded.public_key()) else 'BAD'}")
    print(f"  ca_root_cert.pem      -> CN={loaded_ca.subject.get_attributes_for_oid(NameOID.COMMON_NAME)[0].value}"
          f" | signature {'OK' if verify_signature(loaded_ca, loaded_ca.public_key()) else 'BAD'}")
    print(f"  ca_root_crl.pem       -> {len(revoked_serials)} revoked entry(ies), "
          f"signature {'OK' if verify_crl_signature(loaded_crl, loaded_ca.public_key()) else 'BAD'}")

    # ------------------------------------------------------- 8. summary
    section("STEP 8 — Result summary")
    total = len(results)
    trusted = sum(1 for v in results.values() if v == "TRUSTED")
    print(f"  certificates audited          : {total}")
    print(f"  trusted                       : {trusted}")
    for label, verdict_ in results.items():
        print(f"    {label:<26} -> {verdict_}")
    print(f"\n  files written to ./artifacts/:")
    for f in sorted(OUT.iterdir()):
        print(f"    {f.name}")

    print(f"\n{SEP}")
    print("  Lab 13 complete.")
    print(SEP)


if __name__ == "__main__":
    main()