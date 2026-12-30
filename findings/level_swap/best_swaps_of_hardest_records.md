# The hardest records and their best swap

The records from 10 digits on (see `records_to_5200_digits.md`) that no one-prime swap rules out: 165 of them, 85 of them highly useful. For each, a swap that adds up to four different smaller primes, chosen from the first 15 primes and the primes that would raise a level. **best_gain** is not the best possible: the search stopped at the first swap with gain 0 or more. Where no swap reached 0, it is the best gain found.

A **level swap** takes a highly composite number n whose largest prime P appears once, removes P, and multiplies in a few smaller primes, giving a smaller number m. Its **gain** is (highly composite numbers m is divisible by and n is not) minus (those n is divisible by and m is not). A gain of 0 or more means n is not highly useful: a smaller number does at least as well.

Columns (tab-separated): **digits** (base-10 logarithm), **known_HUN** (1 if highly useful), **best_gain**, **added_primes** (the primes multiplied in). Every record past 961 digits has a swap with gain 0 or more; every highly useful number has none.
