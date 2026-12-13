# Reconstructing power maps from exponent pairs

Computational artifact for Andreas Bernhard, *Reconstructing power maps from exponent pairs. Separation, uniform commutation and a sharp bound at exponent 42*. This is the focused version of [Experiment 010](https://github.com/andebians/math-experiments/tree/62f75890bf96f0d597e50d352cb86daa52f6e18c8fc795590130e16b3d36f153/experiments/010).

## Replay

Run **python3 -B verify.py** in the repository root with Python 3.12, assertions enabled and the standard library (including lzma). No network access, subprocess or disk writes are needed. The [certXiv configuration](certxiv.json) requests a 270-second timeout. This is a TCB-2 computational check. It does not formally verify the mathematical proofs.

1. Enumerate cyclic actions in dimensions 1 through 6, modulo permutations and simultaneous inversion. Check the formula in each class.
2. [separation.py](separation.py) multiplies in the two order-3402 comparisons, checks all 42 functional graphs and both matching permutations, then checks the obstruction for each of 98 separating pairs.
3. [small_square.py](small_square.py) checks the explicit order-2058 examples by repeated multiplication.
4. From [tables.tar.xz](tables.tar.xz), [systems.py](systems.py) recovers primary coordinates and all powers. [graphs.py](graphs.py) computes the canonical form of a finite functional graph by deleting trees and normalising cycles up to rotation. Verify the 607 groups and 14,089 comparisons, check every stored permutation at every power for the 87 square matches, and check the reconstruction from a pair and a count on 797 faces of 498 groups with [coverage.py](coverage.py).
5. [boundary.py](boundary.py) constructs 609 extension models of order 2016, compares the local action tables with affine permutations computed by GAP and checks 555 all-power bijections in 54 square classes. The 609 models can include isomorphic repetitions.

The check depends on stored catalogue exports. It cannot establish catalogue completeness, validate the original catalogue labels independently or certify the coverage argument. A successful run concerns the listed finite checks. The general pairwise reconstruction question is open.

## Regenerate the inputs

Use GAP 4.16.1 with SmallGrp 1.7.0 and PerfGrp 1.0.0. Run from a fresh checkout.

```sh
set -e
mkdir fresh
(cd fresh && gap -A -q -r -b --quitonbreak ../export.g > gap.log)
(cd fresh && gap -A -q -r -b --quitonbreak ../complements.g > boundary.log)
(cd fresh && gap -A -q -r -b --quitonbreak ../affine.g)
python3 - <<'PY'
import tarfile
from pathlib import Path
with tarfile.open("tables.tar.xz","r:xz") as t:
    for entry in t:
        data = t.extractfile(entry).read()
        new = (Path("fresh")/entry.name).read_bytes()
        if entry.name == "boundary.log":
            assert data.startswith(new)  # the archived log adds Python results
        else:
            assert data == new, entry.name
print("All input tables agree")
PY
```

For each catalogue model the six rows give powers 21, 28, 36, 14, 24 and 2. The files [pairs.txt](pairs.txt) and [permutations.txt.gz](permutations.txt.gz) use the order, the two SmallGroups indices and, in the latter file, the images of the elements in one-based AsSSortedList order. The order-2016 supplement uses zero-based indices within its smaller complement tables. See the [full computation notes](https://github.com/andebians/math-experiments/blob/62f75890bf96f0d597e50d352cb86daa52f6e18c8fc795590130e16b3d36f153/experiments/010/boundary.md).

## Provenance

The order-486 base comparison was already recorded in [certXiv:2612.00056v2](https://certxiv.org/abs/certxiv:2612.00056v2). The present artifact checks the extensions and bounded comparisons described above. Code and manuscript preparation used generative AI under human direction.
