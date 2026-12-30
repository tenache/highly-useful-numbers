# Highly composite numbers, by number of digits

One row per size, from 1 to 45,799 digits. For each size it says how close the highly composite numbers of that size come to being highly useful.

- **digits**: the size.
- **hcn**: how many highly composite numbers have that many digits.
- **closest_to_record**: how many more highly composite divisors the best of them would need to beat every smaller number. 0 means a highly useful number has that many digits.
- **fewest_missed**: the fewest smaller highly composite numbers that one of them fails to be divisible by.
- **exact**: 1 if the two numbers before are exact, 0 if they are only a lower bound (the truth is at least that far).
