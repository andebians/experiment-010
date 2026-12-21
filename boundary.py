"""Order 2016 covering list, using the exports of complements.g."""
from collections import Counter
from functools import cache
from itertools import product
from graphs import signature
from systems import Data, lift


def mul(x,y):
    # F_2[t]/(t^3+t+1), with t encoded by 2.
    v = 0
    while y:
        if y & 1:
            v ^= x
        y >>= 1
        x <<= 1
        if x & 8:
            x ^= 11
    return v


def step(n,x,y,sign,frob):
    # Multiply x by the image of y under the specified complement element.
    if n == 288:
        return (x+(-1)**sign*2**frob*y)%7
    assert n==36 and sign==0
    v,i = divmod(x,7)
    w,j = divmod(y,7)
    for _ in range(frob):
        w = mul(w,w)
    for _ in range(i):
        w = mul(w,2)
    return 7*(v^w)+(i+2**frob*j)%7


@cache
def local(n,sign,frob):
    # For (h,q)^t the first coordinate is h q(h) ... q^(t-1)(h).
    m = 2016//n
    rows = [[0]*m]
    for t in range(42):
        rows.append([step(n,x,y,t*sign%2,t*frob%3)
                     for y,x in enumerate(rows[-1])])
    assert rows[1]==list(range(m)) and not any(rows[42])
    return rows


def models(directory,n):
    with (directory/f'q{n}.txt').open() as f:
        def row():
            r = list(map(int,next(f).split()))
            assert len(r)==n
            return r
        for line in f:
            order,i = map(int,line.split())
            assert order==n
            powers = [row() for _ in range(6)]
            assert powers[1]==list(range(n)) and len(set(powers[0]))==1
            signs,ternary = [[row() for _ in range(int(next(f)))] for p in (2,3)]
            if n==36:
                signs = [s for s in signs if not any(s)]
            for (a,s),(b,d) in product(enumerate(signs),enumerate(ternary)):
                blocks = [local(n,x,y) for x,y in zip(s,d)]
                m = 2016//n
                def power(t):
                    return tuple(m*k+h for k,B in zip(powers[t%6],blocks) for h in B[t])
                yield (n,i,a,b),power


def main(directory):
    oracle = {}
    for line in (directory/'affine.txt').read_text().splitlines():
        n,s,d,t,*row = map(int,line.split())
        assert local(n,s,d)[t]==row
        oracle[n,s,d,t] = row
    assert len(oracle)==9*43
    reps = {}
    two = {}
    totals = Counter()
    edges = []
    records = []  # (model, first model with the same squaring graph)
    for n in (288,36):
        for label,power in models(directory,n):
            assert set(power(42))=={power(0)[0]} and all(len(set(power(t)))>1 for t in (6,14,21))
            g = Data(power(0)[0],*(power(t) for t in (21,28,36,14,24)))
            assert g.power(2)==power(2)
            key = tuple(signature(power(2)))
            hist = tuple(tuple(sorted(Counter(power(t)).values())) for t in (2,14))
            assert two.setdefault(hist,key)==key
            totals[n]+=1
            records.append((label,reps[key][0] if key in reps else label))
            if key not in reps:
                reps[key] = label,g,[power(t) for t in range(42)]
                continue
            first,h,rows = reps[key]
            f = lift(g,h)
            assert f, (label,first)
            for t,B in enumerate(rows):
                assert all(f[x]==B[y] for x,y in zip(power(t),f))
            h.cache.clear()
            edges.append((label,first))
    assert totals=={288:586,36:23} and len(reps)==54 and len(edges)==555
    print('normal',totals[288],'nonnormal',totals[36],'square types',len(reps),
          'verified lifts',len(edges))
    print('representatives by complement',sorted(Counter(label[:2] for label,_,_ in reps.values()).items()))
    return records
