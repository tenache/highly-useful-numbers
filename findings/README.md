# Highly useful numbers: the data

A number is **highly composite** if it has more divisors than every smaller number, **highly nested** if more highly composite numbers divide it than divide any smaller number, and **highly useful** if it is both. There are 107 known highly useful numbers; the largest has 961 digits, and none has between 962 and 45,798 digits.

- `lists/`: the numbers themselves (highly useful, highly nested, highly composite).
- `level_swap/`: for every candidate up to 5,200 digits, the smaller number that beats it.
- `near_misses/`: where it came close past 961 digits, spot checks up to 104,000 digits, and a forecast of where it might come close again.
- `branches/`: how the highly useful numbers spread over the branches of the prime tree.
- `pictures/`: charts of how close each size comes.
- `pages/`: interactive pages (open in a browser; they work offline).

Every file that needs explaining has a `.md` with the same name.
