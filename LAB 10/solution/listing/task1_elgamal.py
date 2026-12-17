import random

p = 9942187518320037287
q = 4971093759160018643
g = 5

def mod_inverse(a, m):
    return pow(a, -1, m)

def generate_keys():
    x = random.randrange(2, q)
    h = pow(g, x, p)
    return x, h

def encrypt_char(m, h, k):
    c1 = pow(g, k, p)
    s = pow(h, k, p)
    c2 = (m * s) % p
    return c1, c2

def decrypt_char(c1, c2, x):
    s = pow(c1, x, p)
    s_inv = mod_inverse(s, p)
    return (c2 * s_inv) % p

def main():
    print("=" * 66)
    print("TASK 1: ELGAMAL KEY GENERATION, ENCRYPTION AND DECRYPTION")
    print("=" * 66)

    x, h = generate_keys()
    print("\n[Bob] Public parameters")
    print("  p (prime)        :", p)
    print("  q = (p-1)/2      :", q)
    print("  g (generator)    :", g)
    print("\n[Bob] Key pair")
    print("  x (private key)  :", x)
    print("  h = g^x mod p    :", h)

    message = "SECTOR-7G: MOVE AT 0300 HRS"
    print("\n[Alice] Plaintext :", message)
    print("\n[Alice] Encrypting character by character "
          "(fresh k for every character):\n")
    header = "  {:<4} {:<7} {:<22} {:<22}"
    print(header.format("Char", "ASCII", "c1 = g^k mod p", "c2 = m*h^k mod p"))

    ciphertext = []
    for ch in message:
        k = random.randrange(2, q)
        c1, c2 = encrypt_char(ord(ch), h, k)
        ciphertext.append((c1, c2))
        print("  {:<4} {:<7} {:<22} {:<22}".format(repr(ch), ord(ch), c1, c2))

    plain = "".join(chr(decrypt_char(c1, c2, x)) for c1, c2 in ciphertext)
    print("\n[Bob] Decrypted   :", plain)
    print("[Bob] Match with original plaintext:", plain == message)

    print("\n" + "-" * 66)
    print("Prototype bug: c2 computed WITHOUT reducing modulo p")
    print("-" * 66)
    k_test = 987654321
    s_test = pow(h, k_test, p)
    for ch in "AAA":
        raw = ord(ch) * s_test
        print("  '{}' -> c2 = {}  ({} digits)".format(ch, raw, len(str(raw))))
    print("  Every repeated 'A' gives the identical c2, so an attacker")
    print("  immediately sees which characters repeat in the message.")
    print("  Reducing modulo p hides this: the value wraps around and")
    print("  the ciphertext no longer reveals character equality.")

if __name__ == "__main__":
    main()
