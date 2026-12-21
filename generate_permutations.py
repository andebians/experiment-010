"""Construct a simultaneous witness for each of the 87 pairs in pairs.txt.

Usage: python3 -B generate_permutations.py OUTPUT.gz
The search in systems.lift matches classes of commuting neighbours and extends
over cyclic subgroups. Another search order may give other valid witnesses.
"""
import gzip
import sys
import tarfile
from io import StringIO
from pathlib import Path
from systems import lift, read

ROOT = Path(__file__).resolve().parent


class Text(str):
    def open(self):
        return StringIO(self)


def main(output):
    pairs = [tuple(map(int,row.split())) for row in (ROOT/'pairs.txt').read_text().splitlines()]
    lines = []
    with tarfile.open(ROOT/'tables.tar.xz','r:xz') as tar:
        tables = {e.name:Text(tar.extractfile(e).read().decode('ascii')) for e in tar}
    for n in sorted({p[0] for p in pairs}):
        _,data = read(tables[f'order{n}.txt'],n)
        for _,i,j in (p for p in pairs if p[0]==n):
            image = lift(data[i],data[j])
            if not image:
                raise RuntimeError(f'no witness found for {n} {i} {j}')
            lines.append(' '.join(map(str,[n,i,j,*(v+1 for v in image)])))
    assert len(lines)==87
    # mtime=0 and an empty name make the compressed file reproducible.
    with open(output,'xb') as raw, gzip.GzipFile('', 'wb', 9, raw, mtime=0) as f:
        f.write(('\n'.join(lines)+'\n').encode())
    print(len(lines),'permutations written')


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
