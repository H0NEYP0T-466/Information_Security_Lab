"""
Information Security Lab - Week 10
Task 3: Non-determinism - a fresh random k for every encryption
Name: Muhammad Fezan
Roll No: Fall-23-BSCS-466
Section: L

ElGamal is a randomised (non-deterministic) cryptosystem. The same
plaintext encrypted twice under the same public key must give two
different ciphertexts, otherwise equal ciphertexts would reveal equal
messages and the scheme would be broken by simple comparison.

The randomness comes from k. It must be:
    * fresh for every encryption
    * unpredictable (use secrets, not random, for real deployments)
    * in the range 1 <= k <= q-1
"""

import secrets

p = 9942187518320037287
q = 4971093759160018643
g = 5

x = 3827561093827461520          # Bob's private key
h = pow(g, x, p)                 # Bob's public key


def encrypt_char(m):
    """Encrypt one character with a fresh cryptographically secure k."""
    k = secrets.randbelow(q - 2) + 1        # 1 <= k <= q-1
    c1 = pow(g, k, p)
    c2 = (m * pow(h, k, p)) % p
    return c1, c2, k


def decrypt_char(c1, c2):
    s = pow(c1, x, p)
    return (c2 * pow(s, -1, p)) % p


def encrypt_message(msg):
    return [encrypt_char(ord(ch)) for ch in msg]


def main():
    print("=" * 70)
    print("TASK 3: RANDOMISED k - SAME PLAINTEXT, DIFFERENT CIPHERTEXTS")
    print("=" * 70)

    message = "ATTACK AT DAWN"
    print("\nPlaintext      :", message)
    print("Public key h   :", h)
    print("Private key x  :", x, "(unchanged for both runs)")

    # ---- First encryption -----------------------------------------
    run1 = encrypt_message(message)
    print("\nEncryption #1")
    print("  {:<5} {:<22} {:<22}".format("Char", "c1 = g^k mod p", "c2 = m*h^k mod p"))
    for ch, (c1, c2, k) in zip(message, run1):
        print("  {:<5} {:<22} {:<22}".format(repr(ch), c1, c2))

    # ---- Second encryption of the exact same message --------------
    run2 = encrypt_message(message)
    print("\nEncryption #2 (same plaintext, same public key)")
    print("  {:<5} {:<22} {:<22}".format("Char", "c1 = g^k mod p", "c2 = m*h^k mod p"))
    for ch, (c1, c2, k) in zip(message, run2):
        print("  {:<5} {:<22} {:<22}".format(repr(ch), c1, c2))

    # ---- Comparison ------------------------------------------------
    print("\n" + "-" * 70)
    print("Comparison")
    print("-" * 70)
    same_c1 = sum(1 for a, b in zip(run1, run2) if a[0] == b[0])
    same_c2 = sum(1 for a, b in zip(run1, run2) if a[1] == b[1])
    print("  characters compared   :", len(message))
    print("  identical c1 values   :", same_c1)
    print("  identical c2 values   :", same_c2)
    print("  ciphertexts identical :", run1 == run2)

    # ---- Both still decrypt correctly -----------------------------
    d1 = "".join(chr(decrypt_char(c1, c2)) for c1, c2, k in run1)
    d2 = "".join(chr(decrypt_char(c1, c2)) for c1, c2, k in run2)
    print("\n  decryption of #1     :", d1)
    print("  decryption of #2     :", d2)

    print("\nWhy the two ciphertexts differ")
    print("  Every character was encrypted with its own random k. The first")
    print("  component c1 = g^k changes with k, and the shared secret h^k")
    print("  changes with it, so c2 changes too. An attacker who sees both")
    print("  ciphertexts cannot tell they carry the same plaintext, and")
    print("  comparing ciphertexts reveals nothing about the message.")
    print("\n  With a 64-bit safe prime there are about 2^62 valid values of k,")
    print("  so the chance of two encryptions picking the same k is ~2^-62.")
    print("  That is the whole point of the randomisation: reuse of k is what")
    print("  breaks ElGamal, and randomness is what prevents it.")


if __name__ == "__main__":
    main()
