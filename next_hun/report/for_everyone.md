# Looking for the next highly useful number: one night's search

*Night of 28–29 December 2026. Written for readers who aren't mathematicians.*

## The short version
- We searched overnight for a new "highly useful number", larger than the largest one known (961 digits long).
- **We didn't find one.** But we learned where such numbers tend to show up, and why they have become so rare.
- Near misses come in **bursts**, at about 280, 900, 4,900 and 23,000 digits. Each burst comes right after a number appears that is unusually rich in **2s and 3s**: it can be halved, or divided by 3, more times than any earlier number of its kind.
- On our closeness scale a highly useful number scores below 0. The best number we found past 46,000 digits, at about 65,800 digits, scored about 4,500. In the 23,000-digit burst the best scored about 1,700.

## What is a highly useful number?
Some numbers have more divisors than any smaller number: 12, 24, 36, 48, 60, 120, 360, 720, 5040 and so on. They are called *highly composite numbers*. They are the "most divisible" numbers there are, which is why 12 eggs, 60 minutes and 360 degrees are so handy.

Thomas asked a question about them: how many of these highly composite numbers divide a given number? A **highly useful number** is a highly composite number that wins on that count as well: it is divisible by more of the earlier highly composite numbers than any smaller number is.

There are 107 of them, and the largest has 961 digits. An earlier exact search checked every size up to 45,798 digits and found no more. So a new one, if it exists, is longer than 45,798 digits.

## Why the search can't be exhaustive
Between 46,000 and 100,000 digits there are millions of highly composite numbers. Checking one means comparing it with every smaller one. So the search took samples: it chose a size, looked closely at the numbers there, and measured how far the best of them was from qualifying.

Picking where to look was the whole game, and the plan corrected itself as the night went on. After each round I compared the results with what I had expected. When the data couldn't answer a question, the next round went out to collect it. When it could, the answer decided where to look next.

## What we learned
**1. The "distance" measure works.** Before the search, I checked it against all 1,483 cases where the right answer is known. It never threw out a real highly useful number.

**2. Near misses come in bursts.** The earlier exact search already holds a closeness score for every size up to 45,798 digits. Plotted against size, it shows sharp dips at about 280, 900, 4,900 and 23,000 digits. Between the dips the best numbers are far from qualifying.

**3. The bursts come from 2s and 3s.** Inside the 23,000-digit burst, the best numbers hold 2 to the 24th power: they can be halved 24 times. That's two more halvings than usual at that size. No smaller highly composite number can be halved 25 times, so nobody gets ahead on that count. Just outside the burst, most of the shortfall comes precisely from smaller numbers holding one more 2. So a burst needs the best numbers to hold as many 2s and 3s as any earlier one. The deepest bursts came right after a new record power of 2 and a new record power of 3 appeared close together: at about 265, 1,000, 4,800 and 23,000 digits.

**4. Past 46,000 digits the 2s and 3s alone aren't enough.** From about 52,000 digits the best numbers again hold the top powers of 2 and 3, but now numbers with an extra square get ahead. That's what keeps the closest one there (65,800 digits) about 4,500 short.

## What this means
- A new highly useful number isn't ruled out. We checked 25 narrow windows closely, and swept 46,000–110,000 digits with a cheap but coarse score. A narrow burst could still hide between its sample points.
- The trend is mixed. Between bursts, the typical distance grows roughly in step with the size. The bursts weakened up to 23,000 digits, but the one at 65,800 is about as deep, relative to the competition, as the one at 23,000.
- If one exists, the best places to look are where the best numbers hold the top powers of 2 and 3 and don't fall behind on squares. The cheap score finds such places, and only those need the expensive check.

## The last finding of the night
In the final hours a cheap score replaced most of the expensive checks. It agreed with every expensive check where both were run, and it can sweep a range of sizes quickly. It found one more burst, at about 65,000–69,000 digits. One check there, at 65,800 digits, came out at about 4,500: the closest of the night past 46,000 digits, but still far from qualifying. Measured against how many earlier numbers each one has to beat, this burst is about as deep as the one at 23,000 digits. So the bursts may have stopped getting weaker, and the next search should look densely around 65,000–69,000 digits and further out.
