"""
Lab 9 — Chinese Remainder Theorem (CRT), naive approach
Information Security Lab — Assignment context
Student: Muhammad Fezan (Fall-23-BSCS-466)

Finds the smallest positive integer x satisfying:
    x ≡ 2 (mod 3)
    x ≡ 3 (mod 5)
    x ≡ 2 (mod 7)

Expected answer: x = 23
"""

nums = [3, 5, 7]
rems = [2, 3, 2]


def crt_naive(moduli, residues, limit: int = 100_000):
    """Brute-force CRT: start x = 1, increment until all congruences hold."""
    x = 1
    for step in range(limit):
        satisfied = all(x % moduli[j] == residues[j] for j in range(len(moduli)))
        yield x, satisfied
        if satisfied:
            return
        x += 1
    raise ValueError(f"No solution found below {limit}")


print("=" * 64)
print("CHINESE REMAINDER THEOREM — Naive (brute force) approach")
print("=" * 64)
print(f"\nGiven:")
for m, r in zip(nums, rems):
    print(f"  x ≡ {r} (mod {m})")

print(f"\nAlgorithm:")
print("  x = 1")
print("  while not all(x % nums[j] == rems[j] for every j):")
print("      x += 1")
print("  return x")

print("\n--- Iteration trace (first hits and the solution) ---")
solution = None
for x, ok in crt_naive(nums, rems):
    checks = ' '.join(f"{x}%{m}=={r}" if x % m != r else f"{x}%{m}=={r}✓"
                      for m, r in zip(nums, rems))
    marker = "  <<< SOLUTION" if ok else ""
    print(f"  x = {x:5d}   {checks}{marker}")
    if ok:
        solution = x
        break

if solution is None:
    print("  (search limit reached without solution)")
    raise SystemExit(1)

x = solution

print("\n" + "=" * 64)
print(f"ANSWER: The smallest positive integer x satisfying all")
print(f"        congruences is  x = {x}")
print("=" * 64)

# Verification
print("\nVerification:")
for m, r in zip(nums, rems):
    print(f"  {x} mod {m} = {x % m}   (required {r})  {'OK' if x % m == r else 'FAIL'}")

# Sanity: every smaller positive integer must fail at least one congruence
bad = [k for k in range(1, x) if all(k % m == r for m, r in zip(nums, rems))]
print(f"\n  Smaller positive integers that also satisfy all: {bad}")
print(f"  -> Confirms {x} is indeed the SMALLEST solution.")

# Larger-prime stress test (shows the naive approach is O(product of moduli))
print("\n" + "=" * 64)
print("STRESS TEST — larger coprime moduli (naive approach slows here)")
print("=" * 64)
big_nums = [11, 13, 17, 19, 23]
big_rems = [7, 4, 10, 5, 16]
x2, _ = next((v, ok) for v, ok in crt_naive(big_nums, big_rems, limit=1_100_000) if ok)
print(f"  moduli = {big_nums}")
print(f"  rems   = {big_rems}")
print(f"  x = {x2}")
prod = 1
for m in big_nums:
    prod *= m
print(f"  product of moduli = {prod}")
print(f"  naive steps taken ≈ {x2}  (brute force scans one by one)")
print(f"  -> The naive method is only feasible for small moduli.")
print(f"     Real CRT uses O(n) modular arithmetic (extended Euclid).")