"""
Information Security Lab - Week 10
Task 1: ElGamal key generation, secure encryption and decryption
Name: Muhammad Fezan
Roll No: Fall-23-BSCS-466
Section: L

ElGamal works in the multiplicative group Zp*:
    public parameters : p (prime), g (generator)
    private key       : x, chosen at random from {1, ..., p-2}
    public key        : h = g^x mod p
    encryption        : k random, c1 = g^k mod p, c2 = m * h^k mod p
    decryption        : s = c1^x mod p, m = c2 * s^-1 mod p
"""

import random

# --------------------------------------------------------------------
# Public parameters (64-bit safe prime, p = 2q + 1, g is a generator)
# --------------------------------------------------------------------
p = 9942187518320037287
q = 4971093759160018643
g = 5


def mod_inverse(a, m):
    """Modular multiplicative inverse using the extended Euclidean algorithm."""
    return pow(a, -1, m)


def generate_keys():
    """Bob generates his private key x and publishes h = g^x mod p."""
    x = random.randrange(2, q)          # private key
    h = pow(g, x, p)                    # public key
    return x, h


def encrypt_char(m, h, k):
    """
    Encrypt one character (its ASCII value) with ElGamal.
    The product is reduced modulo p - if this reduction is skipped the
    numbers explode and equal characters leak equal ciphertexts.
    """
    c1 = pow(g, k, p)                   # ephemeral public key
    s = pow(h, k, p)                    # shared secret h^k
    c2 = (m * s) % p                    # masked message, reduced mod p
    return c1, c2


def decrypt_char(c1, c2, x):
    """Recover the character using the modular inverse of the shared secret."""
    s = pow(c1, x, p)                   # same shared secret, rebuilt by Bob
    s_inv = mod_inverse(s, p)
    return (c2 * s_inv) % p


def main():
    print("=" * 66)
    print("TASK 1: ELGAMAL KEY GENERATION, ENCRYPTION AND DECRYPTION")
    print("=" * 66)

    # ---- Bob's key pair -------------------------------------------
    x, h = generate_keys()
    print("\n[Bob] Public parameters")
    print("  p (prime)        :", p)
    print("  q = (p-1)/2      :", q)
    print("  g (generator)    :", g)
    print("\n[Bob] Key pair")
    print("  x (private key)  :", x)
    print("  h = g^x mod p    :", h)

    # ---- Alice encrypts -------------------------------------------
    message = "SECTOR-7G: MOVE AT 0300 HRS"
    print("\n[Alice] Plaintext :", message)
    print("\n[Alice] Encrypting character by character "
          "(fresh k for every character):\n")
    header = "  {:<4} {:<7} {:<22} {:<22}"
    print(header.format("Char", "ASCII", "c1 = g^k mod p", "c2 = m*h^k mod p"))

    ciphertext = []
    for ch in message:
        k = random.randrange(2, q)           # fresh ephemeral key per character
        c1, c2 = encrypt_char(ord(ch), h, k)
        ciphertext.append((c1, c2))
        print("  {:<4} {:<7} {:<22} {:<22}".format(repr(ch), ord(ch), c1, c2))

    # ---- Bob decrypts ---------------------------------------------
    plain = "".join(chr(decrypt_char(c1, c2, x)) for c1, c2 in ciphertext)
    print("\n[Bob] Decrypted   :", plain)
    print("[Bob] Match with original plaintext:", plain == message)

    # ---- Why the missing mod p in the prototype is dangerous ------
    print("\n" + "-" * 66)
    print("Prototype bug: c2 computed WITHOUT reducing modulo p")
    print("-" * 66)
    k_test = 987654321
    s_test = pow(h, k_test, p)
    for ch in "AAA":
        raw = ord(ch) * s_test                      # no % p  (the bug)
        print("  '{}' -> c2 = {}  ({} digits)".format(ch, raw, len(str(raw))))
    print("  Every repeated 'A' gives the identical c2, so an attacker")
    print("  immediately sees which characters repeat in the message.")
    print("  Reducing modulo p hides this: the value wraps around and")
    print("  the ciphertext no longer reveals character equality.")


if __name__ == "__main__":
    main()
