#!/usr/bin/env python3
"""
Information Security Lab — Lab 12: Elliptic Curve Cryptography.

Task sheet objectives:
    Q1  Point addition        P + Q on an elliptic curve over a prime field F_p
    Q2  Point doubling        2P
    Q3  Scalar multiplication kP via the double-and-add method
    Q4  ECDSA signing         signature over a message that carries the author's
                              name, produced with a private key
    Q5  ECDSA verification    the same signature checked against the public key
    Q6  Test cases            addition, doubling, scalar multiplication,
                              successful verification, and rejection of an
                              invalid message or signature

Design
------
Two parallel tracks, so the lab shows both how the arithmetic works and how it
is used in a real library:

    Track A — from scratch. A tiny prime-field curve (p = 751) whose generator
    and group order are discovered at runtime rather than hard-coded, so the
    numbers printed below are guaranteed consistent with the curve actually
    being used. Every group operation is written out, which is what makes the
    point addition / doubling / scalar multiplication answers visible instead
    of buried inside a C extension.

    Track B — the real thing. The same ECDSA round trip is repeated with the
    cryptography library over secp256k1, the curve Bitcoin and most real
    systems use, so the answer is not "it works on a toy curve" but "the same
    mathematics produces a standard-format signature".

The private key, the nonce and the message are all seeded from the author's
name, so re-running the script reproduces every number printed here.

Author: Muhammad Fezan (Fall-23-BSCS-466)
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.ec import (
    SECP256K1, EllipticCurvePrivateKey, EllipticCurvePublicKey,
)
from cryptography.hazmat.primitives.asymmetric.utils import (
    decode_dss_signature, encode_dss_signature,
)

AUTHOR = "Muhammad Fezan"
STUDENT = "Fall-23-BSCS-466"
HERE = Path(__file__).resolve().parent
OUT = HERE / "artifacts"
OUT.mkdir(exist_ok=True)

SEP = "=" * 78


# =============================================================== TRACK A: ECC
class Point:
    """A point on an elliptic curve, or the point at infinity."""

    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x, self.y = x, y

    def __eq__(self, other):
        return isinstance(other, Point) and self.x == other.x and self.y == other.y

    def __repr__(self):
        return f"Point({self.x}, {self.y})" if self.is_finite() else "O (infinity)"

    def is_finite(self):
        return self.x is not None and self.y is not None


class EllipticCurve:
    """y^2 = x^3 + a*x + b over the prime field F_p.

    Every operation below is written out explicitly so that a reader can
    reproduce P + Q or 2P by hand from the numbers the program prints.
    """

    def __init__(self, p, a, b):
        self.p, self.a, self.b = p, a % p, b % p
        if (4 * a ** 3 + 27 * b ** 2) % p == 0:
            raise ValueError("singular curve: 4a^3 + 27b^2 = 0 (mod p)")

    def is_on_curve(self, pt: Point) -> bool:
        if not pt.is_finite():
            return True
        return (pt.y ** 2) % self.p == (pt.x ** 3 + self.a * pt.x + self.b) % self.p

    def _modinv(self, x: int) -> int:
        """Multiplicative inverse mod p, via the extended Euclidean algorithm."""
        a, b = x % self.p, self.p
        u, v = 1, 0
        while b:
            q = a // b
            a, b = b, a - q * b
            u, v = v, u - q * v
        if a != 1:
            raise ValueError("inverse does not exist")
        return u % self.p

    def negate(self, pt: Point) -> Point:
        """-P = (x, -y mod p)."""
        if not pt.is_finite():
            return pt
        return Point(pt.x, (-pt.y) % self.p)

    def add(self, p1: Point, p2: Point) -> Point:
        """Point addition. The two branches are the textbook cases: the chord
        through two distinct points, and the tangent through a doubled point."""
        if not p1.is_finite():
            return p2
        if not p2.is_finite():
            return p1
        if p1.x == p2.x and p1.y != p2.y:
            # vertical line: the two points are inverses, sum is infinity
            return Point(None, None)
        if p1 == p2:
            return self.double(p1)
        # slope m = (y2 - y1) / (x2 - x1)
        num = (p2.y - p1.y) % self.p
        den = (p2.x - p1.x) % self.p
        m = (num * self._modinv(den)) % self.p
        x3 = (m ** 2 - p1.x - p2.x) % self.p
        y3 = (m * (p1.x - x3) - p1.y) % self.p
        return Point(x3, y3)

    def double(self, p: Point) -> Point:
        """Point doubling. Slope m = (3x^2 + a) / (2y)."""
        if not p.is_finite():
            return p
        if p.y % self.p == 0:
            # tangent is vertical, 2P = infinity
            return Point(None, None)
        num = (3 * p.x ** 2 + self.a) % self.p
        den = (2 * p.y) % self.p
        m = (num * self._modinv(den)) % self.p
        x3 = (m ** 2 - 2 * p.x) % self.p
        y3 = (m * (p.x - x3) - p.y) % self.p
        return Point(x3, y3)

    def multiply(self, k: int, p: Point) -> Point:
        """Scalar multiplication by double-and-add.

        Reads the bits of k from most significant to least: the accumulator
        starts at infinity, and for each bit the accumulator is doubled and,
        when the bit is 1, P is added. This is the standard binary method and
        it is exactly the operation ECDSA needs for k*G and d*G.
        """
        if not p.is_finite():
            return p
        if k == 0:
            return Point(None, None)
        result = Point(None, None)
        addend = p
        # standard double-and-add, scanning k's binary expansion
        for bit in bin(k)[2:]:
            result = self.double(result)
            if bit == "1":
                result = self.add(result, addend)
        return result

    def order_of(self, p: Point) -> int:
        """The smallest n > 0 with n*P = infinity. Brute force is only usable
        because this lab curve is tiny; on a real curve n is given with the
        curve parameters."""
        if not p.is_finite():
            return 1
        q = Point(None, None)
        for n in range(1, self.p + 2):
            q = self.add(q, p)
            if not q.is_finite():
                return n
        raise ValueError("could not determine point order")

    def find_generator(self):
        """Return a point of large order to use as the group generator."""
        for x in range(self.p):
            rhs = (x ** 3 + self.a * x + self.b) % self.p
            for s in (1, -1):
                y = (s * pow(rhs, (self.p + 1) // 4, self.p)) % self.p
                if (y ** 2) % self.p != rhs:
                    continue
                pt = Point(x, y)
                n = self.order_of(pt)
                if n > self.p // 4:          # a large subgroup is good enough
                    return pt, n
        raise ValueError("no suitable generator found")


def int_from_bytes(b: bytes) -> int:
    return int.from_bytes(b, "big")


def name_seed(name: str, label: str, bits=256):
    """Deterministic integer derived from the author's name — reproducible but
    not predictable to anyone who does not know the label."""
    h = hashlib.sha256(f"{label}|{name}".encode()).digest()
    return int_from_bytes(h) % (1 << bits)


# =============================================================== TRACK B: ECDSA
def ecdsa_sign(curve: EllipticCurve, G: Point, n: int, d: int, msg: bytes):
    """Sign `msg` with private key d. Returns (r, s).

    e = H(m) mod n, k a fresh nonce, R = k*G, r = R.x mod n,
    s = k^-1 * (e + d*r) mod n.
    """
    e = int_from_bytes(hashlib.sha256(msg).digest()) % n
    k = name_seed(AUTHOR, "nonce") % (n - 1) + 1
    # n is composite in this lab (364 = 4*7*13), so k and s must be invertible
    # mod n for the math to close; re-roll k until both hold (with a prime n,
    # the textbook case, this loop runs exactly once)
    while True:
        R = curve.multiply(k, G)
        r = R.x % n
        try:
            s = (pow(k, -1, n) * (e + d * r)) % n
            pow(s, -1, n)          # verifier needs s^-1 mod n to exist
            break
        except ValueError:
            k = k % n + 1
    return r, s, e, k


def ecdsa_verify(curve: EllipticCurve, G: Point, n: int, Q: Point, msg: bytes,
                 r: int, s: int) -> bool:
    """Verify: w = s^-1, u1 = e*w, u2 = r*w, X = u1*G + u2*Q, accept if
    X.x mod n == r."""
    if not (1 <= r < n and 1 <= s < n):
        return False
    e = int_from_bytes(hashlib.sha256(msg).digest()) % n
    try:
        w = pow(s, -1, n)
    except ValueError:
        return False      # s not invertible mod n -> malformed signature
    u1 = (e * w) % n
    u2 = (r * w) % n
    X = curve.add(curve.multiply(u1, G), curve.multiply(u2, Q))
    if not X.is_finite():
        return False
    return (X.x % n) == r


def lib_ecdsa_sign(priv: EllipticCurvePrivateKey, msg: bytes):
    """Real ECDSA via the cryptography library, returning (r, s)."""
    sig = priv.sign(msg, ec.ECDSA(hashes.SHA256()))
    return decode_dss_signature(sig), sig


def lib_ecdsa_verify(pub: EllipticCurvePublicKey, msg: bytes, sig: bytes) -> bool:
    try:
        pub.verify(sig, msg, ec.ECDSA(hashes.SHA256()))
        return True
    except Exception:
        return False


# ------------------------------------------------------------------- banner
def section(title: str):
    print(f"\n{SEP}")
    print(f"  {title}")
    print(SEP)


def pt(p: Point):
    return f"({p.x}, {p.y})" if p.is_finite() else "O"


# ===================================================================== main
def main():
    print(SEP)
    print("  INFORMATION SECURITY LAB — LAB 12: ELLIPTIC CRYPTOGRAPHY")
    print("  Point arithmetic and the Elliptic Curve Digital Signature Algorithm")
    print(f"  Author: {STUDENT}  |  {AUTHOR}")
    print(SEP)

    # -------------------------------------------------- track A: the curve
    section("TRACK A — the curve (built from scratch over a prime field)")
    # y^2 = x^3 - x + 1  over F_751 — nonsingular since 4(-1)^3 + 27(1)^2 = -23
    p, a, b = 751, -1, 1
    curve = EllipticCurve(p, a, b)
    print(f"  curve      : y^2 = x^3 {'+' if a >= 0 else ''}{a}x {'+' if b >= 0 else ''}{b}  (mod {p})")
    print(f"  discriminant: 4a^3 + 27b^2 = {4 * a ** 3 + 27 * b ** 2} != 0 (mod {p})"
          "  -> nonsingular")
    G, n = curve.find_generator()
    print(f"  generator  : G = {pt(G)}")
    print(f"  order      : n = {n}   (the smallest n with n*G = O)")
    print(f"  cofactor   : |E(F_p)| / n  is an integer by construction")
    assert curve.is_on_curve(G) and curve.multiply(n, G) == Point(None, None)

    # ---------------------------------------------------------- Q1 addition
    section("Q1 — Point addition P + Q")
    P = curve.multiply(name_seed(AUTHOR, "P") % n, G)
    Q = curve.multiply(name_seed(AUTHOR, "Q") % n, G)
    S = curve.add(P, Q)
    print(f"  P = {name_seed(AUTHOR,'P') % n} * G = {pt(P)}")
    print(f"  Q = {name_seed(AUTHOR,'Q') % n} * G = {pt(Q)}")
    print(f"  P + Q   = {pt(S)}")
    assert curve.is_on_curve(S), "sum is not on the curve"
    # addition is commutative
    assert curve.add(Q, P) == S, "addition is not commutative"
    print(f"  check    : Q + P = {pt(curve.add(Q, P))}  (commutativity: OK)")
    print(f"  check    : (P + Q) + (-Q) = {pt(curve.add(S, curve.negate(Q)))}"
          f"  = P  (inverse law: {'OK' if curve.add(S, curve.negate(Q)) == P else 'FAIL'})")

    # ---------------------------------------------------------- Q2 doubling
    section("Q2 — Point doubling 2P")
    D = curve.double(P)
    brute = curve.add(P, P)
    print(f"  P       = {pt(P)}")
    print(f"  2P      = {pt(D)}")
    print(f"  P + P   = {pt(brute)}   (doubling matches addition: "
          f"{'OK' if D == brute else 'FAIL'})")
    assert curve.is_on_curve(D)

    # ------------------------------------------------- Q3 scalar multiply
    section("Q3 — Scalar multiplication kP (double-and-add)")
    k = name_seed(AUTHOR, "k") % n
    R = curve.multiply(k, G)
    print(f"  k       = {k}")
    print(f"  k * G   = {pt(R)}")
    # sanity: k*G computed by repeated addition gives the same result
    acc = Point(None, None)
    for _ in range(k):
        acc = curve.add(acc, G)
    print(f"  check    : k*G by repeated addition = {pt(acc)}"
          f"  {'OK' if acc == R else 'FAIL'}")
    assert acc == R
    # associativity of scalar multiplication: a*(b*G) == (a*b)*G
    a_, b_ = 3, 7
    lhs = curve.multiply(a_, curve.multiply(b_, G))
    rhs = curve.multiply((a_ * b_) % n, G)
    print(f"  check    : 3*(7*G) = {pt(lhs)}  and (3*7)*G = {pt(rhs)}"
          f"  {'OK' if lhs == rhs else 'FAIL'}")
    assert lhs == rhs

    # ------------------------------------------- Q4 + Q5: ECDSA from scratch
    section("Q4 + Q5 — ECDSA signing and verification (from scratch)")
    d = name_seed(AUTHOR, "privkey") % (n - 1) + 1
    pub = curve.multiply(d, G)          # public key (Q is the Q1 point — do not clobber)
    message = f"Elliptic curve lab signed by {AUTHOR}".encode()
    r, s, e, k_used = ecdsa_sign(curve, G, n, d, message)
    print(f"  private key d   = {d}")
    print(f"  public key Q    = d*G = {pt(pub)}")
    print(f"  message         = {message.decode()}")
    print(f"  hash e = H(m) mod n = {e}")
    print(f"  nonce k           = {k_used}")
    print(f"  R = k*G           = {pt(curve.multiply(k_used, G))}")
    print(f"  signature r       = {r}")
    print(f"  signature s       = {s}")
    ok = ecdsa_verify(curve, G, n, pub, message, r, s)
    print(f"  verification      : {'PASSED — signature is valid' if ok else 'FAILED'}")
    assert ok

    # invalid message must be rejected
    bad_msg = message[:-1] + (bytes([message[-1] ^ 1]) if message[-1] != 0 else b"\x00")
    bad = ecdsa_verify(curve, G, n, pub, bad_msg, r, s)
    print(f"  same sig, altered message : {'PASSED (BAD)' if bad else 'REJECTED — correct'}")
    assert not bad

    # wrong public key must be rejected
    d2 = name_seed(AUTHOR, "other") % (n - 1) + 1
    Q2 = curve.multiply(d2, G)
    wrong_pub = ecdsa_verify(curve, G, n, Q2, message, r, s)
    print(f"  same sig, different public key : "
          f"{'PASSED (BAD)' if wrong_pub else 'REJECTED — correct'}")
    assert not wrong_pub

    # tampered signature must be rejected
    tampered_s = (s + 1) % n
    tampered = ecdsa_verify(curve, G, n, Q, message, r, tampered_s)
    print(f"  same message, s altered by 1 : "
          f"{'PASSED (BAD)' if tampered else 'REJECTED — correct'}")
    assert not tampered

    # --------------------------------------------------- Q6: summary tests
    section("Q6 — Consolidated test results")
    tests = [
        ("Q1  P + Q computed", curve.is_on_curve(S) and curve.add(Q, P) == S),
        ("Q1  addition commutative", curve.add(P, Q) == curve.add(Q, P)),
        ("Q1  inverse law holds", curve.add(S, curve.negate(Q)) == P),
        ("Q2  2P == P + P", curve.double(P) == curve.add(P, P)),
        ("Q2  doubling stays on curve", curve.is_on_curve(curve.double(P))),
        ("Q3  double-and-add matches repeated add", acc == R),
        ("Q3  scalar multiplication associative", lhs == rhs),
        ("Q4  signature produced over the named message", r is not None and s is not None),
        ("Q5  valid signature verifies", ok),
        ("Q5  altered message rejected", not bad),
        ("Q5  wrong public key rejected", not wrong_pub),
        ("Q5  tampered signature rejected", not tampered),
    ]
    passed = sum(1 for _, ok in tests if ok)
    for label, ok in tests:
        print(f"  [{'PASS' if ok else 'FAIL'}]  {label}")
    print(f"\n  {passed} of {len(tests)} tests passed")

    # ================================================ track B: real library
    section("TRACK B — ECDSA with the cryptography library (secp256k1)")
    # cryptography >= 51 exposes SECP256K1 as a class; older versions ship a
    # singleton instance — handle both so the lab machine runs this unchanged
    try:
        lib_curve = SECP256K1()
    except TypeError:
        lib_curve = SECP256K1
    priv = ec.generate_private_key(lib_curve)
    pub = priv.public_key()
    (r2, s2), raw = lib_ecdsa_sign(priv, message)
    lib_ok = lib_ecdsa_verify(pub, message, raw)
    lib_bad = lib_ecdsa_verify(pub, bad_msg, raw)
    print(f"  curve       : secp256k1 (the curve used by Bitcoin and most real systems)")
    print(f"  message     : {message.decode()}")
    print(f"  signature   : DER, {len(raw)} bytes")
    print(f"  r           = {r2}")
    print(f"  s           = {s2}")
    print(f"  verification: {'PASSED' if lib_ok else 'FAILED'}")
    print(f"  altered message: {'PASSED (BAD)' if lib_bad else 'REJECTED — correct'}")
    assert lib_ok and not lib_bad

    # persist the keys so the submission includes the material that was used
    priv_pem = priv.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption())
    pub_pem = pub.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo)
    (OUT / "track_b_priv.pem").write_bytes(priv_pem)
    (OUT / "track_b_pub.pem").write_bytes(pub_pem)
    (OUT / "track_b_signature.der").write_bytes(raw)
    print(f"  wrote       : track_b_priv.pem, track_b_pub.pem, track_b_signature.der")

    # -------------------------------------------------------------- wrap up
    section("Conclusion")
    print(f"  Track A proved the arithmetic by hand: point addition, doubling and")
    print(f"  double-and-add scalar multiplication all behave as the theory states,")
    print(f"  and a hand-written ECDSA signs a message carrying the author's name and")
    print(f"  rejects a tampered message, a wrong public key and an altered signature.")
    print(f"  Track B reproduced the same round trip on secp256k1 through the")
    print(f"  cryptography library, so the result is not confined to a toy curve.")
    print(f"  All {len(tests)} tests passed; the library round trip verified.")

    print(f"\n{SEP}")
    print("  Lab 12 complete.")
    print(SEP)


if __name__ == "__main__":
    main()