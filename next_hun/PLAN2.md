# Night of 29-30 December: does squaring the next prime carry the win?

**Questions**
1. Past 961 digits, does the *narrow swap* (drop the largest prime P, square the next prime in line, plus boxes on 2, 3 and 5 only) always beat the loss?
2. At the worst moments, how much of the win comes from the squares?
3. Do the narrow swap's margins at those moments grow with size?

**Exact part (done, 18:00):** `certify/squares.py` -> `certify/squares.tsv`, every record 962-5,200 digits.

**Far part (tonight):** `night2.py` reruns `probe.py` (now also recording the narrow and squares-only gains) at every earlier spot-check size, worst first, then at the map's quietest sizes up to 120,000 digits. Results in `results_sq/`, one line per probe in `results_sq/journal.md`.

**Corrections during the night**
- A record where the narrow swap loses (exact, certain) is a counterexample to the narrow conjecture: probe 0.5% either side of it next, to see how wide the failure is.
- Otherwise keep to the queue. No new probe starts after 06:30; everything stops by 07:00.
