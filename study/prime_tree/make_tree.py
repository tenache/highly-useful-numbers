"""Radial tree of the whole numbers, drawn with primes only.

Each number n hangs from n / P(n), where P(n) is its largest prime, so a path
from the centre spells n's primes from smallest to largest. Drawn as a sunburst:
each number is one wedge, labelled with the prime of its step (never with the
number), sitting just outside the wedge of its parent. Ring k holds numbers
with k prime factors (counted with repeats).

Two modes:
- default: every number up to N. A wedge's angle is proportional to how many of
  those numbers its branch holds. Outer rings have gaps (the cut at N).
- --full-circle: the infinite tree. A wedge's angle is the share of ALL whole
  numbers in its branch, (1/n) * prod(1 - 1/q for primes q < P(n)), so every
  ring is full. Wedges thinner than 1/N of the circle are not drawn: each
  parent gets one light grey "left out" wedge for them. Rings 1 to --depth.

Usage: python make_tree.py [N] [--colors K] [--max-prime M] [--full-circle] [--depth D] [--out FILE]
  N              default mode: largest number drawn; full circle: thinnest
                 wedge drawn is 1/N of the circle (default 30000)
  --colors       how many of the smallest primes get their own colour (default 6);
                 the first 8 use a tested colour-blind-safe palette, the rest are
                 generated hues that get harder to tell apart; all others are grey
  --max-prime    use only primes up to M (both modes); default mode then draws
                 the numbers up to N with no prime above M, and full-circle mode
                 shows the larger primes as one "left out" wedge per parent
  --full-circle  draw the infinite tree (also accepts "--full-circle true")
  --depth        rings drawn in full-circle mode (default 8)
  --out          output file (default: <N>_<K>.html, or <N>_<K>_full<D>.html,
                 with _p<M> added when --max-prime is used, next to this script)
"""
import math, os, sys, argparse, colorsys

def yes(x):
    return str(x).lower() in ('1', 'true', 'yes', 'y', 'on')

ap = argparse.ArgumentParser(description='Draw the whole numbers as a tree of primes.')
ap.add_argument('N', nargs='?', type=lambda x: int(x.replace('_', '')), default=30000)
ap.add_argument('--colors', type=int, default=6)
ap.add_argument('--full-circle', nargs='?', const=True, default=False, type=yes)
ap.add_argument('--depth', type=int, default=8)
ap.add_argument('--max-prime', type=int, default=None)
ap.add_argument('--out', default=None)
args = ap.parse_args()
N = args.N
M = args.max_prime if args.max_prime else N
SUF = f'_p{args.max_prime}' if args.max_prime else ''
HERE = os.path.dirname(os.path.abspath(__file__))

sieve = bytearray([1]) * (N + 1); sieve[0:2] = b'\0\0'
for i in range(2, int(N ** .5) + 1):
    if sieve[i]:
        sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
primes = [p for p in range(2, N + 1) if sieve[p]]

# items: (ring, start angle, angle, label, prime for colour or None, hover attribute[, last ring])
items = []
if not args.full_circle:
    P = [0] * (N + 1)                  # largest prime factor
    for p in primes:
        for m in range(p, N + 1, p):
            P[m] = p
    parent = [0] * (N + 1); depth = [0] * (N + 1)
    for n in range(2, N + 1):
        parent[n] = n // P[n]; depth[n] = depth[parent[n]] + 1
    keep = [P[n] <= M for n in range(N + 1)]   # only numbers with no prime above M
    size = [1 if keep[n] else 0 for n in range(N + 1)]
    for n in range(N, 1, -1):
        if keep[n]:
            size[parent[n]] += size[n]
    start = [0.0] * (N + 1); span = [0.0] * (N + 1); cursor = [0.0] * (N + 1)
    span[1] = 2 * math.pi
    for n in range(2, N + 1):          # ascending n = children in ascending prime order
        if not keep[n]:
            continue
        m = parent[n]
        sh = span[m] * size[n] / (size[m] - 1)
        start[n] = start[m] + cursor[m]; span[n] = sh; cursor[m] += sh
        items.append((depth[n], start[n], sh, str(P[n]), P[n], f'data-n="{n}"'))
    rings = max(d for d, k in zip(depth, keep) if k)
    title = f'Every number from 1 to {N:,}' + (f' with no prime above {M:,}' if args.max_prime else '') + ', as a tree of primes'
    about = ('The centre is 1. Each wedge is one number: multiply the primes on the way out from the centre to it. '
             'A step never uses a smaller prime than the step before, so every number appears exactly once. '
             f'Ring k holds the numbers with k prime factors (up to {rings}). A wedge\'s width is how many numbers lie '
             'in its branch, so 2\'s branch (the even numbers) takes half the circle.')
    default_out = f'{N}_{args.colors}{SUF}.html'
else:
    sys.setrecursionlimit(10000)
    minshare = 1.0 / N
    index = {p: i for i, p in enumerate(primes)}
    def grow(n, Pn, ring, a0, share):
        """Children of n (largest prime Pn, share of all numbers `share`) fill its wedge."""
        if ring > args.depth:
            return
        cur = a0; acc = 1.0; used = 0.0
        i = 0 if Pn == 1 else index[Pn]
        while i < len(primes):
            p = primes[i]
            if p > M:
                break
            c = share * acc / p          # share of all numbers in the branch of n*p
            if c < minshare:
                break
            items.append((ring, cur, c * 2 * math.pi, str(p), p, f'data-n="{n * p}"'))
            grow(n * p, p, ring + 1, cur, c)
            cur += c * 2 * math.pi; used += c; acc *= 1 - 1 / p; i += 1
        rest = share - used
        if rest > 1e-15:
            frm = f'from {primes[i]:,} up' if i < len(primes) else f'above {N:,}'
            why = 'above the prime limit' if i < len(primes) and primes[i] > M else 'too thin to draw'
            items.append((ring, cur, rest * 2 * math.pi, '', None,
                          f'data-r="{n:,} × primes {frm}: {why}"', args.depth))
    grow(1, 1, 1, 0.0, 1.0)
    rings = args.depth
    title = f'The tree of all whole numbers, rings 1 to {rings}'
    about = ('The centre is 1. Each wedge is one number: multiply the primes on the way out from the centre to it. '
             'A step never uses a smaller prime than the step before, so every number has exactly one wedge. '
             'A wedge\'s width is the share of all whole numbers that lie in its branch, so every ring is full: '
             '2\'s branch (the even numbers) takes half, 3\'s (odd multiples of 3) a sixth. '
             f'Wedges thinner than 1/{N:,} of the circle' + (f' and primes above {M:,}' if args.max_prime else '') +
             ' are left out; light grey marks where they and their branches would be.')
    default_out = f'{N}_{args.colors}_full{rings}{SUF}.html'

W = 10000.0                        # ring width
PALETTE = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647']
COL = {}
for i, p in enumerate(primes[:max(0, args.colors)]):
    if i < len(PALETTE):
        COL[p] = PALETTE[i]
    else:                          # golden-angle hues, alternating very dark and very light
        r, g, b = colorsys.hls_to_rgb((i * 0.381966) % 1, 0.3 if i % 2 else 0.8, 0.7)
        COL[p] = '#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255))
OTHER = '#b4b4b4'; REST = '#e6e6e6'
def dark(c):
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b < 0.42
LIGHT_TEXT = {p for p, c in COL.items() if dark(c)}   # white labels on dark fills
def pol(r, a):
    a -= math.pi / 2
    return r * math.cos(a), r * math.sin(a)

wedges = {}; texts = []
for it in items:
    ring, st, sp, lab, p, attr = it[:6]
    last = it[6] if len(it) > 6 else ring   # "left out" wedges reach the outer ring
    r0, r1 = ring * W + 0.03 * W, (last + 1) * W - 0.03 * W
    g = min(0.08 * sp, 0.004)          # small angular gap, so thin wedges stay coloured
    a0, a1 = st + g / 2, st + sp - g / 2
    big = 1 if sp > math.pi else 0
    x0, y0 = pol(r0, a0); x1, y1 = pol(r1, a0); x2, y2 = pol(r1, a1); x3, y3 = pol(r0, a1)
    c = REST if p is None else COL.get(p, OTHER)
    wedges.setdefault(c, []).append(
        f'<path {attr} d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}A{r1:.0f} {r1:.0f} 0 {big} 1 {x2:.1f} {y2:.1f}'
        f'L{x3:.1f} {y3:.1f}A{r0:.0f} {r0:.0f} 0 {big} 0 {x0:.1f} {y0:.1f}Z"/>')
    if not lab:
        continue
    rm = (r0 + r1) / 2
    fs = min(0.8 * rm * sp, 0.8 * W / (0.62 * len(lab)), 0.45 * W)
    am = a0 + sp / 2
    tx, ty = pol(rm, am)
    deg = math.degrees(am) - 90
    if 90 < (deg % 360) < 270:
        deg += 180
    bk = max(0, min(30, int(round(math.log2(max(fs, 1e-9))))))
    cls = f'b{bk}' + (' w' if p in LIGHT_TEXT else '')
    texts.append(f'<text class="{cls}" x="{tx:.1f}" y="{ty:.1f}" font-size="{fs:.2f}" '
                 f'transform="rotate({deg:.3f} {tx:.1f} {ty:.1f})">{lab}</text>')
ext = (rings + 1.2) * W
paths = ''.join(f'<g fill="{c}">{"".join(v)}</g>' for c, v in wedges.items())
svg = (f'<svg id="s" xmlns="http://www.w3.org/2000/svg" viewBox="{-ext} {-ext} {2*ext} {2*ext}">'
       f'<g class="ed">{paths}</g>'
       f'<circle cx="0" cy="0" r="{W}" fill="#222" data-n="1"/>'
       f'<text x="0" y="0" font-size="{0.6*W}" class="root">1</text>'
       f'<g class="lb">{"".join(texts)}</g></svg>')
nxt = next((p for p in primes if p not in COL), None)
legend = ''.join(f'<span><i style="background:{c}"></i>{p}</span>' for p, c in COL.items()) + \
         (f'<span><i style="background:{OTHER}"></i>{nxt} and up</span>' if nxt and nxt <= M else '') + \
         (f'<span><i style="background:{REST};outline:1px solid #ccc"></i>left out</span>' if args.full_circle else '')
html = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
html = (html.replace('%%SVG%%', svg).replace('%%LEGEND%%', legend)
            .replace('%%TITLE%%', title).replace('%%ABOUT%%', about))
out = os.path.abspath(args.out or os.path.join(HERE, default_out))
open(out, 'w', encoding='utf-8').write(html)
print(out, os.path.getsize(out) // 1024, 'KB,', len(items), 'wedges,', rings, 'rings')
