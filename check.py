import sys;sys.set_int_max_str_digits(0)
from search import P
def val(sh):
    n=1
    for c in (sh.split(',') if sh else []):
        for p in P[:int(c)]:n*=p
    return n
M=[l.rstrip('\n').split(' ') for l in open(sys.argv[1]+'/hnn.txt')]
first=[l.split() for l in open('reference/first_search_hnn_2000_digits.txt')]
oe=[int(l.split()[1]) for l in open('reference/b181806.txt') if l.strip() and l[0]!='#']
k=min(len(M),len(first));V=[val(m[5]) for m in M[:k]]
j=min(k,len(oe));print("OEIS terms",j,"match",V[:j]==oe[:j])
print("first search terms",k,"of",len(first),"match",all(v==int(f[0]) and m[2]==f[1] and m[4]==f[2] for v,m,f in zip(V,M,first)))
print("digit counts right",all(len(str(v))==int(m[0]) for v,m in zip(V,M)))
