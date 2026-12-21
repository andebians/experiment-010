"""Read-only replay. Python 3.10 or later, standard library, no network."""
import sys
if not __debug__:
    raise RuntimeError("Run without -O")
sys.dont_write_bytecode = True
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations_with_replacement
from math import comb
from random import Random
from io import StringIO
from hashlib import sha256
import gzip
import tarfile
from systems import read, orders, buckets
from graphs import signature
from separation import compare
from small_square import verify_example
from coverage import check
import boundary

ROOT = Path(__file__).resolve().parent


class TextTable(str):
    def open(self):
        return StringIO(self)

    def read_text(self):
        return self


class Tables(dict):
    def __truediv__(self, key):
        return self[key]


def cyclic():
    # Exponents of a fixed primitive sixth root, up to simultaneous negation.
    for m in range(1, 7):
        groups = defaultdict(set)
        for e in combinations_with_replacement(range(6),m):
            orders6 = tuple(sorted((1,6,3,2,3,6)[i] for i in e))
            inverse = tuple(sorted((-i)%6 for i in e))
            groups[orders6].add(min(e,inverse))
        for key,types in groups.items():
            a,b = key.count(3),key.count(6)
            assert len(types)==((a+1)*(b+1)+int(a%2==b%2==0))//2
        if m==2:
            assert len(groups)==10 and sum(map(len,groups.values()))==13
    print("Cyclic actions: dimensions 1 through 6 OK",flush=True)


def coarse(g):
    # The criterion used by export.g: order of a square and size of its fibre.
    # Odd orders 1, 3, 7, 21 correspond to squaring cycles of length 1, 2, 3, 6.
    order = {}
    for x,(a,b,c) in enumerate(g.coords):
        order[x] = (2 if a!=g.zero else 1)*(3 if b!=g.zero else 1)*(7 if c!=g.zero else 1)
    square = g.power(2)
    for x in set(square):
        n,y = 1,square[x]
        while y!=x:
            n,y = n+1,square[y]
        assert n=={1:1,3:2,7:3,21:6}[order[x]]
    return tuple(sorted(Counter((order[x],k) for x,k in Counter(square).items()).items()))


def census(folder):
    rng = Random(42)
    archive = {}
    for line in gzip.decompress((ROOT/'permutations.txt.gz').read_bytes()).decode().splitlines():
        n,i,j,*images = map(int,line.split())
        assert (n,i,j) not in archive and i<j
        archive[n,i,j] = [v-1 for v in images]
    assert set(archive)=={tuple(map(int,s.split())) for s in (ROOT/'pairs.txt').read_text().splitlines()}
    result = Counter()
    gaps = {int(row.split()[0]):list(map(int,row.split()[1:])) for row in folder['gap.log'].splitlines()[1:]}
    assert set(gaps)==set(orders())
    for n in orders():
        count,data = read(folder/f'order{n}.txt',n)
        square = buckets(data,lambda g:tuple(signature(g.power(2))))
        assert gaps[n]==[count,len(data),len(square)]
        assert square==buckets(data,coarse)  # both comparison methods agree
        result.update(entries=count,groups=len(data),pairs=comb(len(data),2),matches=len(square))
        for g in data.values():
            tests = [check(g,index,rng) for index in [(0,1,2),(1,0,2),(2,0,1)]]
            result.update(covered=int(any(tests)),faces=sum(bool(t) for t in tests))
        for i,j in square:
            f = archive.pop((n,i,j))
            assert sorted(f)==list(range(n))
            for t in range(42):
                a,b = data[i].power(t),data[j].power(t)
                assert all(f[x]==b[y] for x,y in zip(a,f))
    assert not archive and result==dict(entries=16580,groups=607,pairs=14089,matches=87,covered=498,faces=797)
    print("Census and all-power witnesses:",dict(result),flush=True)


if __name__=='__main__':
    for line in (ROOT/'SHA256SUMS').read_text().splitlines():
        digest,name = line.split()
        assert sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    cyclic()
    for invert in (False,True):
        compare(2,7,invert)
    verify_example()
    tables = Tables()
    with tarfile.open(ROOT/'tables.tar.xz','r:xz') as tar:
        for entry in tar:
            assert entry.isfile() and entry.name not in tables
            tables[entry.name] = TextTable(tar.extractfile(entry).read().decode('ascii'))
    census(tables)
    boundary.main(tables)
    print("PASS: finite calculations on explicit models and supplied GAP exports.")
