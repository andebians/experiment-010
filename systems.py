from collections import Counter, defaultdict
from itertools import combinations
from graphs import signature


def orders():
    for n in range(42,2001,42):
        r = n
        for p in (2,3,7):
            while r % p == 0:
                r //= p
        if r == 1:
            yield n


def read(path,n):
    with path.open() as f:
        order,total = map(int,next(f).split())
        assert order == n
        entries = {}
        for line in f:
            i,zero = map(int,line.split())
            assert 1 <= i <= total and i not in entries
            rows = [tuple(int(x)-1 for x in next(f).split()) for _ in range(6)]
            assert all(len(row)==n and min(row)>=0 and max(row)<n for row in rows)
            entries[i] = Data(zero-1,*rows[:5])
            assert entries[i].power(2)==rows[5]
    return total,entries


class Data:
    def __init__(self,zero,x,y,z,y2,z3):
        self.zero = zero
        self.coords = list(zip(x,y,z))
        self.lookup = {v:i for i,v in enumerate(self.coords)}
        assert len(self.lookup)==len(x) and self.lookup[zero,zero,zero]==zero
        self.axes = [set(row)-{zero} for row in (x,y,z)]
        self.adj = {a:set() for side in self.axes for a in side}
        for v in self.coords:
            for a,b in combinations(v,2):
                if zero not in (a,b):
                    self.adj[a].add(b)
                    self.adj[b].add(a)
        self.classes = []
        for side in self.axes:
            types = defaultdict(list)
            for a in sorted(side):
                types[frozenset(self.adj[a])].append(a)
            self.classes.append(list(types.values()))
        self.primary = []
        for p,row,unit,g in [(2,x,x,1),(3,y,y2,2),(7,z,z3,3)]:
            powers = {0:[zero]*len(x),1:row}
            prev = row
            for j in range(1,p):
                prev = tuple(unit[a] for a in prev)
                powers[pow(g,j,p)] = prev
            assert prev == row and len(powers)==p
            self.primary.append(powers)
        self.roots = tuple(sum(all(a==zero or d%p==0 for p,a in zip((2,3,7),v))
                               for v in self.coords) for d in (2,3,6,7))
        self.graph = tuple(tuple(sorted((len(c),tuple(len(self.adj[c[0]] & side)
                                   for side in self.axes)) for c in part)) for part in self.classes)
        self.cache = {}

    def power(self,t):
        if t not in self.cache:
            self.cache[t] = tuple(self.lookup[v] for v in zip(*(P[t%p] for P,p in zip(self.primary,(2,3,7)))))
        return self.cache[t]


def buckets(data,key):
    groups = defaultdict(list)
    for i,g in data.items():
        groups[key(g)].append(i)
    return {pair for ids in groups.values() for pair in combinations(ids,2)}


def lift(g,h):
    def parts(m):
        return {c[0]:(k,len(c),tuple(len(m.adj[c[0]] & a) for a in m.axes))
                for k,part in enumerate(m.classes) for c in part}
    left,right = parts(g),parts(h)
    match = {}
    def extend():
        if len(match)==len(left):
            return True
        x = max((v for v in left if v not in match),key=lambda v:sum(a in match for a in g.adj[v]))
        seen = set(match.values())
        for y in right:
            if y in seen or left[x]!=right[y]:
                continue
            if all((a in g.adj[x])==(b in h.adj[y]) for a,b in match.items()):
                match[x] = y
                if extend():
                    return True
                del match[x]
        return False
    if not extend():
        return False
    targets = {c[0]:c for part in h.classes for c in part}
    f = {g.zero:h.zero}
    for k,p in enumerate((2,3,7)):
        A,B = g.primary[k],h.primary[k]
        def reps(row,m):
            return [x for x in row if x==min(m[j][x] for j in range(1,p))]
        for c in g.classes[k]:
            for x,y in zip(reps(c,A),reps(targets[match[c[0]]],B),strict=True):
                for j in range(1,p):
                    f[A[j][x]]=B[j][y]
    image = [h.lookup[f[x],f[y],f[z]] for x,y,z in g.coords]
    assert sorted(image)==list(range(len(g.coords)))
    for t in range(42):
        a,b = g.power(t),h.power(t)
        assert all(image[u]==b[v] for u,v in zip(a,image))
    return image
