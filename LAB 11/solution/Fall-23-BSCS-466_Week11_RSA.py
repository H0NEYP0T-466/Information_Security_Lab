"""
Assignment 2 — RSA Public-Key Cryptosystem + PKI + Small-Prime Security Audit
Information Security Lab (Lab 11 task sheet)
Student: Muhammad Fezan (Fall-23-BSCS-466)

Scenario: Junior Information Security Analyst at a regional logistics firm.
The operations manager must send "ROUTE-A: HOLD TRUCK 14" (plus the analyst's
name) from a branch office to headquarters over an untrusted network using RSA.

Tasks:
  1. RSA key generation, encryption & decryption (small primes p=3,q=11 first,
     then larger primes).
  2. Security audit of small primes: factor n, recover phi(n), derive the
     private key d, and decrypt intercepted ciphertext without authorization.
  3. Written explanation of why small primes are insecure and the role of PKI.
"""

import math
import hashlib

# ---------------------------------------------------------------------------
# Reduced alphabet for the SMALL-PRIME stage
# ---------------------------------------------------------------------------
# n = 33, so every plaintext number must be < 33. Raw ASCII (space = 32,
# 'A' = 65) does not fit, so the small-prime stage uses a compact alphabet:
#     A..Z -> 0..25,  ' ' -> 26,  '-' -> 27,  ':' -> 28,  ',' -> 29
# This is exactly the kind of pre-processing real RSA implementations perform
# (block/padding schemes such as OAEP), and it is why raw RSA is never fed
# arbitrary text directly.
ALPHABET = {c: i for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ -,")}
REV = {v: k for k, v in ALPHABET.items()}


def encode(msg: str) -> list:
    missing = [c for c in msg.upper() if c not in ALPHABET]
    if missing:
        raise ValueError(f"Small-prime alphabet cannot encode: {set(missing)}")
    return [ALPHABET[c] for c in msg.upper()]


def decode(nums: list) -> str:
    return ''.join(REV[n] for n in nums)


STUDENT_NAME = "Fezan"
# Full dispatch (ASCII, used with the larger-prime stage)
PLAINTEXT = f"ROUTE-A: HOLD TRUCK 14 - {STUDENT_NAME}"
# Short dispatch that fits the small-prime compact alphabet
SHORT_DISPATCH = "HOLD TRUCK"


# ---------------------------------------------------------------------------
# RSA primitives
# ---------------------------------------------------------------------------
def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a


def egcd(a: int, b: int):
    """Extended Euclidean Algorithm. Returns (g, x, y) with ax + by = g."""
    if a == 0:
        return b, 0, 1
    g, y, x = egcd(b % a, a)
    return g, x - (b // a) * y, y


def modinv(e: int, phi: int) -> int:
    """Modular inverse of e modulo phi (i.e. the private exponent d)."""
    g, x, _ = egcd(e, phi)
    if g != 1:
        raise ValueError(f"Modular inverse does not exist (gcd({e},{phi}) = {g})")
    return x % phi


def factors(n: int) -> list:
    """Trial-division factorisation — trivial for small n, infeasible for real RSA."""
    f = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            f.append(d)
            n //= d
        d += 1
    if n > 1:
        f.append(n)
    return f


def rsa_keygen(p: int, q: int):
    n = p * q
    phi = (p - 1) * (q - 1)
    # Smallest public exponent e coprime to phi
    e = 3
    while gcd(e, phi) != 1:
        e += 2
    d = modinv(e, phi)
    return {"p": p, "q": q, "n": n, "phi": phi, "e": e, "d": d}


def encrypt(msg: str, e: int, n: int) -> list:
    return [pow(ord(ch), e, n) for ch in msg]


def decrypt(ct: list, d: int, n: int) -> str:
    return ''.join(chr(pow(c, d, n)) for c in ct)


# ===========================================================================
# TASK 1 — RSA key generation, encryption & decryption
# ===========================================================================
print("=" * 74)
print("TASK 1. RSA KEY GENERATION, ENCRYPTION & DECRYPTION")
print("=" * 74)

print("\n--- Stage A: Small primes (p = 3, q = 11) — quick testing ---")
p1, q1 = 3, 11
k1 = rsa_keygen(p1, q1)
print(f"  p = {k1['p']}, q = {k1['q']}")
print(f"  n = p*q = {k1['n']}")
print(f"  phi(n) = (p-1)(q-1) = {k1['phi']}")
print(f"  public exponent e = {k1['e']}   (coprime to phi)")
print(f"  private exponent d = e^-1 mod phi = {k1['d']}")
print(f"\n  Public key  (e, n) = ({k1['e']}, {k1['n']})")
print(f"  Private key (d, n) = ({k1['d']}, {k1['n']})")

# n = 33 is too small for raw ASCII (space = 32, 'A' = 65). Use the compact
# alphabet so every symbol maps into [0, 32].
pt_small = SHORT_DISPATCH
print(f"\n  Plaintext (compact alphabet, all symbols < n = {k1['n']}): {pt_small}")
m_nums = encode(pt_small)
print(f"  Numeric blocks: {m_nums}")
ct1 = [pow(m, k1['e'], k1['n']) for m in m_nums]
print(f"  Ciphertext (c = m^e mod n): {ct1}")
pt_back_nums = [pow(c, k1['d'], k1['n']) for c in ct1]
print(f"  Decrypted blocks: {pt_back_nums}")
pt_back = decode(pt_back_nums)
print(f"  Decrypted text: {pt_back}")
assert pt_back == pt_small
print("  [OK] Round-trip successful with small primes.")

print("\n  Why a compact alphabet here?")
print(f"    n = {k1['n']}, so every plaintext block must be < {k1['n']}.")
bad = [c for c in PLAINTEXT if ord(c) >= k1['n']]
print(f"    The full dispatch has {len(bad)} characters with ord() >= n, e.g.")
for c in list(dict.fromkeys(bad))[:4]:
        print(f"      '{c}' -> ord = {ord(c)}")
print("    Those would wrap around modulo n and decrypt to the wrong symbol.")
print("    Real RSA handles this with block encoding + padding (OAEP) and a")
print("    modulus far larger than any plaintext block — see Stage B.")

print("\n--- Stage B: Larger primes (realistic scale) ---")
p2, q2 = 61, 53
k2 = rsa_keygen(p2, q2)
print(f"  p = {k2['p']}, q = {k2['q']}")
print(f"  n = {k2['n']},  phi = {k2['phi']}")
print(f"  e = {k2['e']},  d = {k2['d']}")
print(f"  Public key  (e, n) = ({k2['e']}, {k2['n']})")
print(f"  Private key (d, n) = ({k2['d']}, {k2['n']})")

ct2 = encrypt(PLAINTEXT, k2['e'], k2['n'])
print(f"\n  Plaintext: {PLAINTEXT}")
print(f"  Ciphertext: [{len(ct2)} integers]")
print(f"  First 5 cipher ints: {ct2[:5]}")
pt_back2 = decrypt(ct2, k2['d'], k2['n'])
print(f"  Decrypted : {pt_back2}")
assert pt_back2 == PLAINTEXT
print("  [OK] Round-trip successful with larger primes (n=3233, all ord < n).")


# ===========================================================================
# TASK 2 — Security audit of small primes
# ===========================================================================
print("\n" + "=" * 74)
print("TASK 2. SECURITY AUDIT — FACTORISING SMALL n (EVE BREAKS THE CHANNEL)")
print("=" * 74)
print(f"\n  The operations team used p = {p1}, q = {q1} for quick testing.")
print(f"  An attacker who sees the PUBLIC key (e={k1['e']}, n={k1['n']})")
print(f"  can recover the PRIVATE key in milliseconds.")

print("\n--- Step 1: Factor n (trial division) ---")
fac = factors(k1['n'])
print(f"  n = {k1['n']} = {' * '.join(str(f) for f in fac)}")
p_rec, q_rec = fac[0], fac[1]
print(f"  Recovered p = {p_rec}, q = {q_rec}")

print("\n--- Step 2: Recompute phi(n) ---")
phi_rec = (p_rec - 1) * (q_rec - 1)
print(f"  phi(n) = (p-1)(q-1) = {phi_rec}")

print("\n--- Step 3: Derive private exponent d ---")
d_rec = modinv(k1['e'], phi_rec)
print(f"  d = e^-1 mod phi = {k1['e']}^-1 mod {phi_rec} = {d_rec}")
print(f"  Real private key d = {k1['d']}")
assert d_rec == k1['d']
print("  [MATCH] Recovered d equals the legitimate private key.")

print("\n--- Step 4: Decrypt the INTERCEPTED ciphertext ---")
intercepted = ct1
eve_blocks = [pow(c, d_rec, k1['n']) for c in intercepted]
print(f"  Attacker intercepts ciphertext: {intercepted}")
print(f"  Attacker decrypts with recovered d = {d_rec}:")
print(f"  Recovered numeric blocks: {eve_blocks}")
dec_by_eve = decode(eve_blocks)
print(f"  >>> {dec_by_eve} <<<")
assert dec_by_eve == pt_small
print("  [BREACH] Eve read the confidential dispatch WITHOUT the private key.")

print("\n--- Why small primes are insecure ---")
print("  * RSA security rests entirely on the difficulty of factoring n.")
print(f"  * n = {k1['n']} has only {k1['n'].bit_length()} bits — factorable by trial")
print("    division in a handful of operations, by hand even.")
print("  * Real RSA uses 2048-bit (or larger) n, i.e. two ~1024-bit primes.")
print("    The number of candidates to trial-divide is astronomically large;")
print("    no known classical algorithm can factor such n in feasible time.")
print("  * Small n also breaks the encoding: any character with ord(c) >= n")
print(f"    decrypts incorrectly (modulo wrap-around). With n = {k1['n']}, most")
print("    printable ASCII fails.")
print("  * A regional logistics firm using p=3, q=11 would have every dispatch")
print("    readable by any eavesdropper on the untrusted network.")


# ===========================================================================
# TASK 3 — Role of PKI
# ===========================================================================
print("\n" + "=" * 74)
print("TASK 3. WHY ENCRYPTION ALONE IS NOT ENOUGH — THE ROLE OF PKI")
print("=" * 74)

print("\n[3.1] The problem encryption does NOT solve")
print("  RSA guarantees CONFIDENTIALITY: only the holder of d can read a")
print("  message encrypted with the matching (e, n). It says NOTHING about")
print("  WHOSE public key you are using.")
print()
print("  Attack (active MITM on key distribution):")
print("    1. HQ publishes its public key (e_HQ, n_HQ).")
print("    2. Eve, on the untrusted network, replaces it with (e_E, n_E),")
print("       a key pair SHE controls.")
print("    3. The branch encrypts the dispatch with Eve's public key,")
print("       believing it is HQ's.")
print("    4. Eve decrypts, reads 'ROUTE-A: HOLD TRUCK 14', re-encrypts")
print("       with HQ's real public key, and forwards it.")
print("    5. HQ decrypts successfully. Nobody notices. Eve read everything.")
print()
print("  This is exactly the key-distribution failure seen in Lab 8, but now")
print("  against public-key crypto. Encryption without authentication is")
print("  vulnerable to public-key substitution.")

print("\n[3.2] How PKI solves it")
print("  A Public Key Infrastructure binds an identity to a public key via a")
print("  digital certificate issued by a trusted Certificate Authority (CA).")
print()
print("  Chain of trust in this logistics scenario:")
print("    * HQ generates its key pair and applies to a CA (e.g. a corporate")
print("      or industry CA) for a certificate.")
print("    * The CA verifies HQ's identity, then issues a certificate:")
print("        Cert_HQ = { HQ identity | (e_HQ, n_HQ) | expiry }_signed_with_CA_private_key")
print("    * The branch receives Cert_HQ and:")
print("        a) Verifies the CA's signature using the CA's public key, which")
print("           it already trusts (pre-installed root store).")
print("        b) Checks the certificate has not expired or been revoked")
print("           (checking the CRL / OCSP).")
print("        c) Only then uses (e_HQ, n_HQ) from the certificate.")
print()
print("  Because Eve cannot forge the CA's signature, she cannot substitute")
print("  her own key. Even if she sits on the network, she cannot produce a")
print("  valid certificate for 'Headquarters' — she can only forward the real")
print("  one, which binds the key to HQ, not to her.")

print("\n[3.3] What PKI provides (that raw RSA does not)")
print("  1. AUTHENTICATION   — the public key genuinely belongs to HQ.")
print("  2. INTEGRITY        — the certificate cannot be tampered with.")
print("  3. NON-REPUDIATION  — HQ cannot deny it issued the key; a message")
print("     signed with HQ's private key is attributable to HQ.")
print("  4. REVOCATION       — a compromised key is published to a CRL so")
print("     branches stop accepting it.")
print()
print("  Bottom line: encryption protects the message in transit, but PKI")
print("  protects the key itself. In an untrusted network you need both —")
print("  otherwise you are just encrypting for whoever controls the channel.")

print("\n" + "=" * 74)
print("END OF ASSIGNMENT 2 (RSA)")
print("=" * 74)