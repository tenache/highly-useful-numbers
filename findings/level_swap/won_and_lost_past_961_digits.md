# What the best swap wins and loses, 961 to 5,200 digits

For every record past the last highly useful number (961 digits) up to 5,200 digits, the best swap found by a full search of up to four added primes, split into its two parts. This is the only one of the three files whose gain is the best.

A **level swap** takes a highly composite number n whose largest prime P appears once, removes P, and multiplies in a few smaller primes, giving a smaller number m. Its **gain** is (highly composite numbers m is divisible by and n is not) minus (those n is divisible by and m is not). A gain of 0 or more means n is not highly useful: a smaller number does at least as well.

Columns (tab-separated): **digits** (base-10 logarithm), **h** (highly composite divisors), **won** (highly composite numbers the smaller number gains), **lost** (those that needed P), **gain** (won − lost), **added_primes**. The loss stays small (at most 184); the win usually grows, but dips in bursts (to a gain of +10 near 963 digits and +28 near 4,860).
