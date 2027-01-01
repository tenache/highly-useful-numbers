"""What is the last HUN (961 digits) good for? Structural facts, and a proven prime built from it."""
import sys, math, time; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); import common as C
import numpy as np
d = C.load(1990); E = d['E']; P = [int(p) for p in C.primes_upto(60000)]; hun = d['hun']; h = d['h']; lnn = d['lnn']
HI = np.nonzero(hun)[0]; last = HI[-1]; N = C.value(E[last], P); e = E[last]
print(f'the last HUN N: {len(str(N))} digits, {int((e > 0).sum())} distinct primes (2 .. {P[int((e > 0).sum()) - 1]}), divisible by {h[last]} HCN')
print('1. lcm of all 107 HUN equals N:', bool((E[HI].max(0) == e).all()))
M = np.maximum.accumulate(E[:last + 1].astype(np.int16), axis=0)
eq = np.nonzero(np.all(M == e, axis=1))[0]
first_bad = int(np.nonzero(~np.all(E[:last] <= e, axis=1))[0][0])
print(f'2. N is divisible by every one of the first {first_bad} HCN (all HCN below {lnn[first_bad]/math.log(10):.1f} digits);'
      f' lcm of the first j HCN equals N for j in: {[int(j) + 1 for j in eq[:5]]}{" ..." if len(eq) > 5 else ""}')
if len(eq) == 0:
    j = first_bad; dif = e.astype(int) - M[j - 1]
    print(f'   lcm of those {j} HCN is N divided by', '·'.join(f'{P[i]}^{int(a)}' if a > 1 else str(P[i]) for i, a in enumerate(dif) if a))
tau = math.prod(int(a) + 1 for a in e if a)
print(f'3. as a cyclic group Z/N: {len(str(tau))}-digit number of subgroups (tau(N)); one subgroup of each HCN order up to 10^{lnn[first_bad]/math.log(10):.0f}')
# 4. the smallest k with kN + 1 prime, proven by Pocklington (p - 1 = kN is completely factored)
def mr(m, a):
    dd, s = m - 1, 0
    while dd % 2 == 0: dd //= 2; s += 1
    x = pow(a, dd, m)
    if x in (1, m - 1): return True
    for _ in range(s - 1):
        x = x * x % m
        if x == m - 1: return True
    return False
t0 = time.time(); k = 0
while True:
    k += 1; p = k * N + 1
    if mr(p, 2) and all(mr(p, a) for a in (3, 5, 7, 11, 13, 17, 19, 23)): break
print(f'4. smallest k with kN + 1 probably prime: k = {k} ({time.time()-t0:.0f} s); p has {len(str(p))} digits')
qs = sorted(set(P[i] for i in range(len(e)) if e[i]) | {q for q in P[:200] if k % q == 0})
kk = k
for q in qs:
    while kk % q == 0: kk //= q
assert kk == 1, 'k has a large prime factor'
assert pow(2, p - 1, p) == 1
wit = {}
t0 = time.time()
for q in qs:
    for a in P[:40] + P[330:600]:            # every prime up to 2137 is a square mod p (p = 1 mod each), so q = 2 needs a bigger witness
        if pow(a, p - 1, p) == 1 and math.gcd(pow(a, (p - 1) // q, p) - 1, p) == 1: wit[q] = a; break
    else: raise SystemExit(f'no witness for {q}')
print(f'   Pocklington certificate: a witness for each of the {len(qs)} primes dividing p - 1 ({time.time()-t0:.0f} s); '
      f'witness 2 works for {sum(1 for a in wit.values() if a == 2)} of them. p is PROVEN prime.')
with open(HERE / 'last_hun_prime.txt', 'w') as f:
    f.write(f'# p = k*N + 1 with N the last HUN (961 digits) and k = {k}; p is prime by Pocklington with the witnesses below.\n')
    f.write(f'k {k}\np {p}\n' + ''.join(f'witness {q} {a}\n' for q, a in wit.items()))
print('   written to', HERE / 'last_hun_prime.txt')
print(f'   so the field F_p has a primitive d-th root of unity for every divisor d of N: exact Fourier transforms of every HCN length below 10^{lnn[first_bad]/math.log(10):.0f}')
