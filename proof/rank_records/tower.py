# The search for a "final boss": one number at the top of every list of division records.
# Level 0: the 107 highly useful numbers (HUN, from the repo's list, up to 961 digits).
# Level k+1: numbers divisible by more level-k numbers than any smaller number.
# A record holder is the lcm of the level-k numbers dividing it, so only the lcm-closure
# of level k needs checking. Repeat until a level equals the one before (a fixed point).
# Then intersect the fixed list with the 9 numbers that are HCN, HNN and rank records
# (records of ordered factorizations): 1, 4, 12, 24, 48, 120, 240, 360, 720.
import re, sys
from math import lcm
path = sys.argv[1] if len(sys.argv) > 1 else r"C:\nat\highly-useful-numbers\data\HUN list to 2000 digits.txt"
txt = open(path, encoding="utf8").read()
level = sorted({int(x) for x in re.findall(r"^\s{3}(\d+)\s*$", txt, re.M)})
print("level 0 (HUN):", len(level), "numbers")

def closure(A):
    C = set(A); frontier = set(A)
    while frontier:
        new = {lcm(x, y) for x in frontier for y in A} - C
        C |= new; frontier = new
    return sorted(C)

k = 0
while True:
    rec, best = [], -1
    for n in closure(level):
        g = sum(1 for a in level if n % a == 0)
        if g > best: best = g; rec.append(n)
    k += 1
    print("level", k, ":", len(rec), "numbers, top has", len(str(rec[-1])), "digits")
    if rec == level: break
    level = rec
chain = all(level[i + 1] % level[i] == 0 for i in range(len(level) - 1))
print("fixed list is a divisibility chain:", chain)
print("final boss (top of every level) has", len(str(level[-1])), "digits")
nine = [1, 4, 12, 24, 48, 120, 240, 360, 720]
print("in the fixed list and among the 9:", [n for n in nine if n in set(level)])
