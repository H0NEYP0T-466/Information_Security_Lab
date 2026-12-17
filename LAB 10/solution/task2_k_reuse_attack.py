"""
Information Security Lab - Week 10
Task 2: Cryptanalysis - exploiting reuse of the ephemeral key k
Name: Muhammad Fezan
Roll No: Fall-23-BSCS-466
Section: L

Theory
------
Two messages are encrypted with the SAME ephemeral key k:

    C1 = (c1, c2a) = (g^k mod p,  m1 * h^k mod p)
    C2 = (c1, c2b) = (g^k mod p,  m2 * h^k mod p)

Both ciphertexts share the same first component c1, which is how the
attacker notices the reuse. The secret part h^k is identical in both,
so it cancels when the two second components are divided:

    c2b / c2a = (m2 * h^k) / (m1 * h^k) = m2 / m1   (mod p)

Therefore:

    m2 = c2b * m1 * (c2a)^-1 mod p

The private key x is never used and never needed.
"""

p = 9942187518320037287
q = 4971093759160018643
g = 5

# Bob's keys (the attacker does not know x)
x = 3827561093827461520
h = pow(g, x, p)

# The junior developer's hardcoded ephemeral key
k_hardcoded = 123456789

m1 = "ATTACK AT DAWN"      # known plaintext (14 characters)
m2 = "RETREAT 0600HR"      # unknown plaintext, same k, same length


def encrypt_char(m, k):
    return pow(g, k, p), (m * pow(h, k, p)) % p


def recover_message(c1a, c2a, c1b, c2b, known_m1):
    """Recover the unknown message using only public data and m1."""
    return (c2b * known_m1 * pow(c2a, -1, p)) % p


def main():
    print("=" * 70)
    print("TASK 2: KEY-REUSE ATTACK ON ELGAMAL")
    print("=" * 70)
    print("\n[Bob] public key h = g^x mod p :", h)
    print("[Bob] private key x            : hidden from the attacker")

    # ---- Alice encrypts both messages with the SAME k --------------
    print("\n[Alice] m1 =", m1, " (known to the enemy)")
    print("[Alice] m2 =", m2, " (secret, must be recovered)")
    print("        (both messages are the same length, so the attacker")
    print("         can pair character i of one with character i of the other)")
    print("\n[Alice] Encrypting both messages with k =", k_hardcoded)
    print("        (the hardcoded session key - this is the vulnerability)")

    ct1 = [encrypt_char(ord(ch), k_hardcoded) for ch in m1]
    ct2 = [encrypt_char(ord(ch), k_hardcoded) for ch in m2]

    hdr = "\n  {:<5} {:<14} {:<24} {:<24}"
    print(hdr.format("Pos", "c1 (both)", "c2 of m1", "c2 of m2"))
    for i in range(min(len(ct1), len(ct2))):
        c1a, c2a = ct1[i]
        c1b, c2b = ct2[i]
        print("  {:<5} {:<14} {:<24} {:<24}".format(i, c1a, c2a, c2b))

    # ---- The eavesdropper attacks ---------------------------------
    print("\n" + "-" * 70)
    print("[Eve] Same c1 in both ciphertexts -> k was reused.")
    print("[Eve] Applying  m2 = c2b * m1 * (c2a)^-1 mod p")
    print("-" * 70)

    recovered = ""
    for i in range(min(len(ct1), len(ct2))):
        c1a, c2a = ct1[i]
        c1b, c2b = ct2[i]
        m2_char = recover_message(c1a, c2a, c1b, c2b, ord(m1[i]))
        recovered += chr(m2_char)
        print("  position {:>2}: m1 = {:<3} -> recovered m2 = {:<3} ({!r})".format(
            i, ord(m1[i]), m2_char, chr(m2_char)))

    print("\n[Eve] Recovered message :", recovered)
    print("[Eve] Correct           :", recovered == m2)
    print("[Eve] Private key x used: no - the attack needs only h, p, g, m1")

    # ---- The fix --------------------------------------------------
    print("\n[Fix] Generate a fresh random k for every single encryption.")
    print("      One reused k in a two-message system destroys the")
    print("      confidentiality of the second message completely.")


if __name__ == "__main__":
    main()
