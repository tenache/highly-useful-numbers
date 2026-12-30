# Highly nested numbers up to 45,798 digits

Every highly nested number with at most 45,798 digits (23,507 of them), smallest first. A number is highly nested if more highly composite numbers divide it than divide any smaller number.

One number per line, six columns separated by spaces:

1. **digits**: how many digits the number has.
2. **log10**: its base-10 logarithm (the number itself is too long to write out).
3. **highly composite divisors**: how many highly composite numbers divide it.
4. **highly composite missed**: how many highly composite numbers smaller than it do not divide it.
5. **highly useful**: 1 if it is also highly composite (so highly useful), 0 if not. 107 lines have 1.
6. **shape**: the number, written as levels. `9,5,3` means the first 9 primes appear at least once, the first 5 at least twice and the first 3 at least three times, so the number is 2³·3³·5³·7²·11²·13·17·19·23. An empty shape is the number 1.
