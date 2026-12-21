"""Compare freshly exported GAP tables with tables.tar.xz.

Usage: python3 -B compare_tables.py DIRECTORY
"""
import sys
import tarfile
from pathlib import Path


def main(folder):
    root = Path(__file__).resolve().parent
    same = 0
    with tarfile.open(root/'tables.tar.xz','r:xz') as tar:
        for entry in tar:
            old = tar.extractfile(entry).read()
            new = (Path(folder)/entry.name).read_bytes()
            if entry.name=='boundary.log':
                # The first line names the software. The archived log continues
                # with two lines printed by boundary.py.
                a = old.decode().splitlines()
                b = [r for r in new.decode().splitlines() if not r.startswith('#I')]
                assert len(b)==5 and a[1:5]==b[1:],entry.name
                print('archived:',a[0])
                print('fresh:   ',b[0])
            else:
                assert old==new,entry.name
                same += 1
    print(same,'files agree byte for byte, boundary.log agrees after its version line')


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
