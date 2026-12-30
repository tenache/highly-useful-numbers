# Records up to 5,200 digits and their best one-prime swap

Every highly composite number up to 5,200 digits that is divisible by more highly composite numbers than every smaller highly composite number (1,700 of them). A highly useful number must be one of these.

A **level swap** takes a highly composite number n whose largest prime P appears once, removes P, and multiplies in a few smaller primes, giving a smaller number m. Its **gain** is (highly composite numbers m is divisible by and n is not) minus (those n is divisible by and m is not). A gain of 0 or more means n is not highly useful: a smaller number does at least as well.

Columns (tab-separated):
- **digits**: size, as the base-10 logarithm.
- **h**: how many highly composite numbers divide it.
- **best_single_gain**: the best gain from removing P and adding one of the first 15 primes (2 to 47) only (`None`: no such swap exists). Larger primes were not tried here, so this is not the best one-prime swap overall.
- **best_q_index**: which prime was added (0 = 2, 1 = 3, …; -1: none).
- **known_HUN**: 1 if it is highly useful.
