"""
Lab 8 — Diffie-Hellman Key Exchange with Man-in-the-Middle (MITM) Attack
Information Security Lab — Assignment context
Student: Muhammad Fezan (Fall-23-BSCS-466)

Q1. DH key exchange between Alice and Bob using prime p and base g.
    Private keys derived from the student's name.
Q2. MITM attack: Eve intercepts and replaces the public values.
Q3. Separate secret keys: Alice<->Eve and Bob<->Eve. Verified with name.
Q4. Written explanation of how Eve intercepts, reads and modifies.
"""

import hashlib

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
# A 7-digit prime: small enough to print and follow by hand, large enough that
# the private exponents derived from the name are not degenerate (with p = 23 the
# hash could land on b = 1, which would make Bob's "private" key uselessly trivial).
# Production DH uses 2048-bit+ safe primes (RFC 3526) with g = 2.
p = 1000003
g = 2

STUDENT_NAME = "Fezan"


def name_to_private(name: str, mod: int) -> int:
    """Derive a private key from the student name (SHA-256 -> int mod p-1)."""
    h = int(hashlib.sha256(name.encode()).hexdigest(), 16)
    priv = 2 + (h % (mod - 3))          # private key in [2, p-2]
    assert 2 <= priv <= mod - 2, "private exponent out of range"
    return priv


def public_key(priv: int, g: int, p: int) -> int:
    return pow(g, priv, p)


def shared_secret(other_public: int, priv: int, p: int) -> int:
    return pow(other_public, priv, p)


# ---------------------------------------------------------------------------
# Q1 — Honest Diffie-Hellman between Alice and Bob
# ---------------------------------------------------------------------------
print("=" * 72)
print("Q1. HONEST DIFFIE-HELLMAN KEY EXCHANGE (Alice <-> Bob)")
print("=" * 72)
print(f"Public parameters:  p = {p},  g = {g}")

alice_priv = name_to_private(STUDENT_NAME, p)
bob_priv = name_to_private(STUDENT_NAME + "Bob", p)

alice_pub = public_key(alice_priv, g, p)
bob_pub = public_key(bob_priv, g, p)

print(f"\nAlice: private a = {alice_priv}   (derived from name '{STUDENT_NAME}')")
print(f"Bob:   private b = {bob_priv}     (derived from name '{STUDENT_NAME}Bob')")

print(f"\nAlice computes A = g^a mod p = {g}^{alice_priv} mod {p} = {alice_pub}")
print(f"Bob   computes B = g^b mod p = {g}^{bob_priv} mod {p} = {bob_pub}")

# Exchange happens over the channel
alice_secret_honest = shared_secret(bob_pub, alice_priv, p)
bob_secret_honest = shared_secret(alice_pub, bob_priv, p)

print(f"\nAfter exchange:")
print(f"  Alice computes s = B^a mod p = {bob_pub}^{alice_priv} mod {p} = {alice_secret_honest}")
print(f"  Bob   computes s = A^b mod p = {alice_pub}^{bob_priv} mod {p} = {bob_secret_honest}")
assert alice_secret_honest == bob_secret_honest, "Honest DH failed!"
print(f"\n[OK] Shared secret established: {alice_secret_honest}")


# ---------------------------------------------------------------------------
# Q2 + Q3 — MITM attack by Eve
# ---------------------------------------------------------------------------
print("\n" + "=" * 72)
print("Q2/Q3. MAN-IN-THE-MIDDLE ATTACK — Eve intercepts the channel")
print("=" * 72)

# Eve generates her own private/public key pair
eve_priv_alice = name_to_private("Eve" + STUDENT_NAME, p)
eve_priv_bob = name_to_private("Eve" + STUDENT_NAME + "X", p)
eve_pub_alice = public_key(eve_priv_alice, g, p)
eve_pub_bob = public_key(eve_priv_bob, g, p)

print(f"\nEve creates two key pairs (one per leg of the conversation):")
print(f"  Leg Alice<->Eve : private = {eve_priv_alice}, public = {eve_pub_alice}")
print(f"  Leg Bob<->Eve   : private = {eve_priv_bob}, public = {eve_pub_bob}")

print("\n--- Interception ---")
print(f"1. Alice sends A = {alice_pub} toward Bob.  Eve INTERCEPTS it.")
print(f"   Eve forwards her own public value E1 = {eve_pub_alice} to Alice,")
print(f"   pretending it came from Bob.")
print(f"2. Bob sends B = {bob_pub} toward Alice. Eve INTERCEPTS it.")
print(f"   Eve forwards her own public value E2 = {eve_pub_bob} to Bob,")
print(f"   pretending it came from Alice.")

# Q3 — separate shared secrets
alice_secret_mitm = shared_secret(eve_pub_alice, alice_priv, p)   # Alice thinks it's Bob
bob_secret_mitm = shared_secret(eve_pub_bob, bob_priv, p)         # Bob thinks it's Alice
eve_secret_from_alice = shared_secret(alice_pub, eve_priv_alice, p)
eve_secret_from_bob = shared_secret(bob_pub, eve_priv_bob, p)

print("\n--- Resulting shared secrets ---")
print(f"  Alice <-> Eve : Alice computes {alice_pub}^{alice_priv} mod {p} = {alice_secret_mitm}")
print(f"                  Eve   computes {alice_pub}^{eve_priv_alice} mod {p} = {eve_secret_from_alice}")
assert alice_secret_mitm == eve_secret_from_alice
print(f"  [MATCH] Alice-Eve shared secret = {alice_secret_mitm}")

print(f"\n  Bob   <-> Eve : Bob   computes {bob_pub}^{bob_priv} mod {p} = {bob_secret_mitm}")
print(f"                  Eve   computes {bob_pub}^{eve_priv_bob} mod {p} = {eve_secret_from_bob}")
assert bob_secret_mitm == eve_secret_from_bob
print(f"  [MATCH] Bob-Eve shared secret = {bob_secret_mitm}")

print(f"\n  Alice's secret ({alice_secret_mitm}) != Bob's secret ({bob_secret_mitm})")
print("  -> The two legs now have DIFFERENT keys. Eve holds both.")

# Verification using the student name
print("\n--- Verification (using student name) ---")
v = hashlib.sha256(STUDENT_NAME.encode()).hexdigest()[:8]
print(f"  SHA-256('{STUDENT_NAME}')[:8] = {v}")
print(f"  Alice-Eve key XOR tag = {alice_secret_mitm ^ int(v, 16)}")
print(f"  Bob-Eve   key XOR tag = {bob_secret_mitm ^ int(v, 16)}")


# ---------------------------------------------------------------------------
# Q4 — Eve reads and modifies the communication
# ---------------------------------------------------------------------------
print("\n" + "=" * 72)
print("Q4. HOW EVE INTERCEPTS, READS AND MODIFIES THE COMMUNICATION")
print("=" * 72)

PLAINTEXT = "ROUTE-A: HOLD TRUCK 14"


def keystream(key: int, n: int) -> bytes:
    """SHA-256 counter mode: expand the shared secret into n pseudorandom bytes."""
    seed = key.to_bytes((key.bit_length() + 7) // 8 or 1, "big")
    out, i = b"", 0
    while len(out) < n:
        out += hashlib.sha256(seed + i.to_bytes(4, "big")).digest()
        i += 1
    return out[:n]


def xor_encrypt(msg, key: int) -> bytes:
    """Encrypt: plaintext XOR keystream(key). Decrypt is the same operation —
    feed the ciphertext bytes back in and the keystream cancels out."""
    data = msg.encode() if isinstance(msg, str) else msg
    return bytes(c ^ k for c, k in zip(data, keystream(key, len(data))))


print(f"\nMessage Alice wants to send:  {PLAINTEXT}")

# Alice encrypts with her (wrong) shared key
ct = xor_encrypt(PLAINTEXT, alice_secret_mitm)
print(f"Alice encrypts with key {alice_secret_mitm}:")
print(f"  ciphertext (hex) = {ct.hex()}")

# Eve decrypts with the key she shares with Alice
pt_back = xor_encrypt(ct, eve_secret_from_alice).decode()
print(f"Eve decrypts with key {eve_secret_from_alice}:")
print(f"  plaintext = {pt_back!r}")
assert pt_back == PLAINTEXT, "Eve failed to read Alice's message"
print("  -> Eve READS the message. No one knows.")

# Eve modifies it
MODIFIED = "ROUTE-A: DELIVER TO WAREHOUSE 9"
ct2 = xor_encrypt(MODIFIED, eve_secret_from_alice)
print(f"Eve modifies it to: {MODIFIED}")
print(f"Eve re-encrypts with the Alice-leg key: {ct2.hex()}")
print(f"Eve forwards to Bob, who decrypts with key {bob_secret_mitm}...")

# Bob decrypts with his key — but Eve re-encrypted with Alice's key,
# so for Bob to read it Eve must re-encrypt with Bob's key instead.
# Correct MITM: Eve decrypts with Alice's key, re-encrypts with Bob's key.
ct_for_bob = xor_encrypt(MODIFIED, bob_secret_mitm)
pt_bob = xor_encrypt(ct_for_bob, bob_secret_mitm).decode()
print(f"Correct MITM — Eve re-encrypts with Bob's key ({bob_secret_mitm}):")
print(f"  Bob decrypts -> {pt_bob!r}")
assert pt_bob == MODIFIED
print("  -> Bob receives the tampered message and believes it came from Alice.")

print("\n--- Summary of the MITM ---")
print("  1. Eve sits between Alice and Bob, controlling the channel.")
print("  2. She establishes a shared key with Alice (pretending to be Bob).")
print("  3. She establishes a shared key with Bob (pretending to be Alice).")
print("  4. Every message Alice sends: Eve decrypts with key1, reads it,")
print("     re-encrypts with key2, forwards to Bob. Bob never suspects.")
print("  5. The attack succeeds because Diffie-Hellman provides NO")
print("     authentication of the public values — only secrecy of the")
print("     private exponents. Without a PKI / digital signatures, Alice")
print("     cannot prove A came from Alice, and Bob cannot prove B came")
print("     from Bob.")