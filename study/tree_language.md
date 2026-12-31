# Thomas's tree: shared language for talking about HUN

Thomas understands the problem best through a picture he calls the **weighted whole number tree** (or graph).
This file fixes the words so we mean the same thing. When explaining the research to Thomas, use these terms.
Written 2026-12-30, from a conversation. Examples are computed by `tree_examples.py` (this folder).

## The tree
- The root is 1. A path from the root lists primes in non-decreasing order; the node is their product.
  1-2-2-3-5 is 60. 1-2-2-2-3-3-5 is 360.
- Each node has children for every prime ≥ its last prime. So every whole number appears exactly once.
- **Left** means smaller.
- **Below a node** (its subtree): the counts of all primes before the last one are fixed, and only the last
  prime or bigger ones get added. Below 60 = 1-2-2-3-5, the 2 appears exactly twice and the 3 exactly once,
  forever. So **360 is not below 60**; it hangs below 1-2-2-2 (and below 72 = 1-2-2-2-3-3).
- **Twig**: one prime on a path. "The last twig" of an HCN is its largest prime, which it uses once.

## The three kinds of node
- **HCN**: no node to its left has more divisors. HCN live on a thin spine: their paths use 2 most, then 3,
  then 5..., never skip a prime, and never use a later prime more often than an earlier one.
- **h(n)**: how many HCN "fit inside" n: the HCN whose prime combination is a sub-combination of n's path
  (not only its ancestors). We count 1 and n itself: h(24) = 6 (1, 2, 4, 6, 12, 24).
- **HNN** (highly nested, OEIS A181806): no node to its left has as many HCN fitting inside.
- **HUN**: both. Up to 10^8: 1, 2, 4, 12, 24, 48, 120, 240, 360, 720, 5040, 10080, 15120, 166320, 332640,
  665280, 8648640, 17297280, 21621600, 43243200. The last one known has 961 digits.

## Blacking out vs swapped out (two different things)
- **Blacking out a node** = painting its whole subtree black, forever: done only when no HUN can appear
  anywhere below it, to infinity.
  - 3 is black: everything below it is odd, and no odd number but 1 is an HCN.
  - 60 can be blacked out: the only HCN below it is 60 itself, and 60 is not a HUN (48 beats it).
  - A node can **not** be blacked out exactly when a HUN hangs below it: the nodes on a HUN's path to the
    root. For 360: 1, 2, 4, 8, 24, 72.
- **Swapped out** = one node is shown not to be a HUN, by finding a node to its left with at least as many
  HCN inside. Says nothing about the subtree.
  - **72 is swapped out, yet the HUN 360 hangs right below it.** 72 = 1-2-2-2-3-3: cut the last 3, graft a 2,
    get 48 = 1-2-2-2-2-3. Both have 7 HCN inside (72: 1, 2, 4, 6, 12, 24, 36; 48: 1, 2, 4, 6, 12, 24, 48),
    and 48 is smaller.
  - 432 = 1-2-2-2-2-3-3-3 is swapped out by 288 (both h = 8), yet the HUNs 15120 and 166320 are below it.
  - So the research never blacks out subtrees from a swap: it asks "is this one node a HUN?" of every
    candidate in turn, and nothing gets skipped.

## The swap, in tree terms
- **Cut** the last twig (the largest prime P) and **graft** a few smaller twigs whose product is below P,
  so the new node lands to the left.
- Example: 60 = 1-2-2-3-5. Cut 5, graft 2-2: 48 = 1-2-2-2-2-3. 60 has 6 HCN inside, 48 has 7. 60 is an HCN
  but not a HUN.
- Why small HUN exist: 360's last twig is 5, so only 2·2 or 3 can be grafted. 2·2 gives 288, which loses 4
  HCN (60, 120, 180, 360) and gains 1 (48). No room to graft anything better.
- At research sizes: P is around 200,000 (at 90,000 digits) and the graft is something like 2·5·1361.
  Lost: the few big HCN that needed P. Gained: the HCN slightly "rounder" than n, which fit once the small
  twigs are there.
- Research words: "narrow", "active", "full" are families of grafts tried (which small primes are allowed).

## The race
Thomas's framing: **it is a race between blacking out and creating new.** Yes, with one precision:
- A race won *on average* (blacking out faster than HCN/HNN are created) is not enough: both HCN and HNN go on
  forever, and a sparser set can still meet the other infinitely often.
- The race has to be won **at every node**: in each swap, gained (HCN that fit thanks to the grafted twigs)
  against lost (HCN that needed the cut twig). Gained ≥ lost means the node is not a HUN.
- **The lead grows with size**: closest race won by 528 around 5,000 digits, by 1,351 around 94,000 digits.
- **Closest finish**: when a prime that appeared once is about to appear twice (research: "level-2 reset") and
  a long stretch without primes follows (a "prime gap"): the twig to graft is then far away and expensive.
  At 1129 (next prime 1151) the version of the swap the proof uses lost; adding 2 and 5 to the graft won.
- The proof needs a promise that primes never thin out too much; the Riemann hypothesis gives one.

## The conjecture, in tree terms
- Draw the path from the root to every HUN. That **living tree** is all that can never be painted black.
  **Conjecture: the living tree is finite.**
- Equivalently: on the chain 1-2-2-2-..., some node 2^a can be blacked out (HCN use 2 more and more often,
  so every large HCN is below any fixed 2^a; if the last HUN uses 2 e times, 2^(e+1) is black).
- To black it out, prove that every node below some size loses its race. Checking node by node (done to
  95,900 digits, every candidate swapped out) colours a long stretch, never the infinite subtree.

## R1, the open piece, three ways (30 December)
R1 is what C3 still needs once the prime side is settled (Dudek plus the verified gap list). Pictures, in four
levels each: `study/r1/r1_explained.html` (artifact "R1 in pictures").
- **Shopping budget.** Each champion (HCN) has a little spare money: how far it can wander from the ideal path
  and still be a champion. At each reset there is one thing worth buying, a second copy of the next prime; its
  price is set by the prime gap. R1a: the money doesn't run out too fast as numbers grow. R1b: someone actually
  spends it on that item, not on something else.
- **The tree.** The champions follow a path close to the ideal path. To stop a new HUN at a reset, some champion
  must already have grafted the next twig twice; the farther the twig, the further it must lean off the ideal
  path. R1a: champions can always lean that far. R1b: they really lean toward that twig.
- **The long jump.** The prime gap is a ditch, the champions' spare budget is the jump. Dudek says how wide the
  ditch can be. R1a: the jump shrinks more slowly than the widest ditch. R1b: the jumper jumps forward across
  the ditch, not sideways.

## Stalks: counting whole chains instead of single HCN (31 December)
- A **stalk** is a chain of HCN going straight down the tree, each one the previous with the next prime added as
  a new last twig. Example: **720 → 5040 → 55440 → 720720** (2 four times, 3 twice, then 5, 7, 11, 13: each
  step adds the next prime). The next one, ×17, is not an HCN.
- **A stalk never skips and never restarts**: once adding the next prime stops giving an HCN, the stalk is over
  for good (proved, `next_hun/night7/FAMILIES.md`, Lemma R).
- All 5.2 million HCN up to 96,000 digits sit on only 24,019 stalks. Around 90,000 digits about 300 stalks grow
  side by side, a new one starts about every 1.3 steps, and each lasts about 370 steps. At 4.3 million digits:
  about 850 side by side, a new one every 9 steps, each lasting about 7,500 steps.
- **The race in stalks.** Cutting the last twig P costs **one node per stalk** (each stalk that fits under n
  loses its newest node). Grafting the next twig at one level can bring in **whole stalks** (every node of an
  old stalk that fits once the graft is there). So one old stalk can beat the whole loss.
- Every candidate from 5,200 to 96,000 digits is beaten by grafting at a single level. From 30,000 digits on,
  one old stalk alone beats the loss.
- A HUN would have to be ahead of every old stalk at every level at once. So far, stalks get longer and longer compared
  with how many grow side by side, which makes that harder and harder (not yet known to go on forever).

## Research words ↔ tree words
| Research | Tree |
| --- | --- |
| level k, c_k | how many primes appear at least k times on the path |
| HCN m divides n | m's path fits inside n's (sub-combination) |
| h-record, HNN | no node to the left has as many HCN inside |
| level swap | cut the last twig, graft smaller twigs |
| gain | gained minus lost in the race at that node |
| level-2 reset | a prime that appeared once starts appearing twice |
| prime gap | a long stretch with no new twig to graft |
| benefit (ben), largest benefit B | how far a champion leans off the ideal path; the biggest lean in a stretch |
| price of q² | how far a champion must lean to carry the next twig twice |
| family, run R(u) | a stalk: the same repeats, then each next prime in turn |
| census A(r) | how many stalks grow side by side when P is the last twig |
| shell of level k | old stalks with one more copy at level k that fit once that twig is grafted |

Current status of the research: `next_hun/night4/REPORT.md` (and later reports); this file holds the language,
not the latest numbers.
