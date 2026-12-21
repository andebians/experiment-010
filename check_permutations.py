"""Check witnesses against the raw GAP tables. Imports nothing from this project.

Usage: python3 -B check_permutations.py [permutations.txt.gz]
For each pair the six exported maps have exponents 21, 28, 36, 14, 24, 2.
Commuting with the first five suffices for all exponents. Indeed g^21, g^28 and
g^36 are the primary parts of g, their product is g, and g is determined by them.
A bijection f commuting with exponents 21, 28, 36 preserves these parts.
Powers 14 and 24 act on the parts of order 3 and 7 as the primitive roots 2 and 3,
so f commutes with every unit power on each part and with deletion of parts.
"""
import gzip
import sys
import tarfile
from pathlib import Path

EXPONENTS = (21,28,36,14,24,2)


def main(path):
    root = Path(__file__).resolve().parent
    pairs = [tuple(map(int,s.split())) for s in (root/'pairs.txt').read_text().splitlines()]
    tables = {}
    with tarfile.open(root/'tables.tar.xz','r:xz') as tar:
        for n in {p[0] for p in pairs}:
            rows = tar.extractfile(f'order{n}.txt').read().decode('ascii').splitlines()[1:]
            for k in range(0,len(rows),7):
                index = int(rows[k].split()[0])
                tables[n,index] = [list(map(int,r.split())) for r in rows[k+1:k+7]]
    seen = []
    for line in gzip.decompress(Path(path).read_bytes()).decode('ascii').splitlines():
        n,i,j,*f = map(int,line.split())
        if sorted(f)!=list(range(1,n+1)):
            raise SystemExit(f'not a permutation: {n} {i} {j}')
        for t,P,Q in zip(EXPONENTS,tables[n,i],tables[n,j]):
            for x in range(n):
                if f[P[x]-1]!=Q[f[x]-1]:
                    raise SystemExit(f'failure: {n} {i} {j} exponent {t} element {x+1}')
        seen.append((n,i,j))
    if seen!=pairs or len(set(seen))!=87:
        raise SystemExit('the list of pairs differs from pairs.txt')
    print(len(seen),'permutations commute with the powers',*EXPONENTS)


if __name__=='__main__':
    root = Path(__file__).resolve().parent
    main(sys.argv[1] if len(sys.argv)>1 else root/'permutations.txt.gz')
