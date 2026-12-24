#!/usr/bin/env python3
"""Small-range, exact audit tools for HCN/HNN/HUN experiments.

This intentionally reproduces only the elementary search up to LIMIT.  It is
not a substitute for the missing 45,798-digit enumerator or its certificates.
Requires: Python 3 and NumPy.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

import numpy as np

LIMIT = 2_000_000


@dataclass(frozen=True)
class ExchangeWitness:
    source_prime: int
    destination_prime: int
    competitor: int
    h_competitor: int
    h_candidate: int


def prime_sieve(n: int) -> list[int]:
    is_prime = bytearray(b"\x01") * (n + 1)
    is_prime[:2] = b"\x00\x00"
    for p in range(2, int(n**0.5) + 1):
        if is_prime[p]:
            start = p * p
            is_prime[start : n + 1 : p] = b"\x00" * (((n - start) // p) + 1)
    return [p for p in range(2, n + 1) if is_prime[p]]


def factorization(n: int, primes: list[int]) -> list[tuple[int, int]]:
    """Return [(prime, exponent), ...] for n, with no zero exponents."""
    out: list[tuple[int, int]] = []
    remainder = n
    for p in primes:
        if p * p > remainder:
            break
        exponent = 0
        while remainder % p == 0:
            remainder //= p
            exponent += 1
        if exponent:
            out.append((p, exponent))
        if remainder == 1:
            break
    if remainder > 1:
        out.append((remainder, 1))
    return out


def enumerate_small(limit: int):
    """Return HCNs, h(n), HNNs, and prime list up to limit."""
    divisor_count = np.zeros(limit + 1, dtype=np.int32)
    for k in range(1, limit + 1):
        divisor_count[k::k] += 1

    hcn: list[int] = []
    best_divisors = 0
    for n in range(1, limit + 1):
        if divisor_count[n] > best_divisors:
            best_divisors = int(divisor_count[n])
            hcn.append(n)

    h = np.zeros(limit + 1, dtype=np.int32)
    for H in hcn:
        h[H::H] += 1

    hnn: list[int] = []
    best_h = 0
    for n in range(1, limit + 1):
        if h[n] > best_h:
            best_h = int(h[n])
            hnn.append(n)

    primes = prime_sieve(int(limit**0.5) + 1)
    return hcn, h, hnn, primes


def first_offender_partition(
    candidate: int, hcn: list[int], primes: list[int]
) -> tuple[Counter[int], int, int]:
    """Partition HCN <= candidate not dividing candidate by first bad prime.

    Returns (counts_by_prime, number_of_HCN_through_candidate, h(candidate)).
    The counts must sum to Q(candidate) - h(candidate).
    """
    a_pairs = factorization(candidate, primes)
    a = {p: e for p, e in a_pairs}
    max_prime_index = len(primes)
    counts: Counter[int] = Counter()
    q = 0
    for H in hcn:
        if H > candidate:
            break
        q += 1
        alpha = dict(factorization(H, primes))
        for p in primes[:max_prime_index]:
            if alpha.get(p, 0) > a.get(p, 0):
                counts[p] += 1
                break
    h_candidate = sum(1 for H in hcn if H <= candidate and candidate % H == 0)
    assert sum(counts.values()) == q - h_candidate
    return counts, q, h_candidate


def one_unit_exchange_witness(
    n: int, h: np.ndarray, primes: list[int]
) -> ExchangeWitness | None:
    """Search m = n * p_i / p_j < n (i < j) with h(m) >= h(n)."""
    factors = factorization(n, primes)
    h_n = int(h[n])
    for j in range(1, len(factors)):
        p_j, exponent_j = factors[j]
        if exponent_j == 0:
            continue
        for i in range(j):
            p_i = factors[i][0]
            m = (n // p_j) * p_i
            if m >= n:
                raise AssertionError("Exchange did not decrease the integer")
            h_m = int(h[m])
            if h_m >= h_n:
                return ExchangeWitness(p_i, p_j, m, h_m, h_n)
    return None


def main() -> None:
    hcn, h, hnn, primes = enumerate_small(LIMIT)
    hcn_set = set(hcn)
    hnn_set = set(hnn)
    hun = sorted(hcn_set & hnn_set)

    print(f"LIMIT={LIMIT:,}")
    print(f"HCNs={len(hcn)} HNNs={len(hnn)} HUNs={len(hun)}")
    print("HUNs:", hun)

    # The strict-record correction: 6 ties the previous maximum at 4.
    print(f"h(4)={int(h[4])}, h(6)={int(h[6])}; 6 is HCN={6 in hcn_set}, HNN={6 in hnn_set}")

    late_non_hnn = [n for n in hcn if n > 221_760 and n not in hnn_set]
    print("Non-HNN HCNs above 221,760:")
    for n in late_non_hnn:
        witness = one_unit_exchange_witness(n, h, primes)
        if witness is None:
            print(f"  NO ONE-UNIT EXCHANGE: {n} (h={int(h[n])})")
        else:
            print(
                f"  {n}: {witness.source_prime}/{witness.destination_prime} "
                f"-> {witness.competitor}; "
                f"h({witness.competitor})={witness.h_competitor} "
                f">= h({n})={witness.h_candidate}"
            )

    # Example of the exact first-offender partition on a nontrivial HCN.
    example = 1_441_440
    counts, q, h_example = first_offender_partition(example, hcn, primes)
    print(f"First-offender partition for N={example:,}:")
    print("  counts:", dict(sorted(counts.items())))
    print(f"  sum={sum(counts.values())}; Q(N)={q}; h(N)={h_example}; Q-h={q-h_example}")


if __name__ == "__main__":
    main()
