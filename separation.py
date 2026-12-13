"""Direct power-map check for the bilinear examples. No GAP needed."""
from collections import Counter, defaultdict
from itertools import product
from graphs import signature


def maps(p,q,dot,invert,dim):
    # One of B,W is a line and the other is a copy of the first space.
    line = list(product(range(p),repeat=1))
    space = list(product(range(p),repeat=dim))
    B,W = (space,line) if dot else (line,space)
    xs = list(product(space,B,W,range(2),range(q)))
    number = {x:i for i,x in enumerate(xs)}

    def mul(x,y):
        a,b,w,i,h = x
        c,d,z,j,k = y
        sign = 1-2*i
        beta = (sum(u*v for u,v in zip(a,d)),) if dot else tuple(d[0]*u for u in a)
        return (tuple((u+v)%p for u,v in zip(a,c)),
                tuple((u+sign*v)%p for u,v in zip(b,d)),
                tuple((u+sign*(v+t))%p for u,v,t in zip(w,z,beta)),
                i^j,(h+(sign if invert else 1)*k)%q)

    row = [0]*len(xs)
    powers = []
    for _ in range(2*p*q):
        powers.append(row)
        row = [number[mul(xs[j],x)] for j,x in zip(row,xs)]
    assert not any(row)
    assert all(any(powers[len(powers)//r]) for r in (2,3,7) if len(powers)%r==0)
    return powers


def match(g,h,by_row,p):
    yproj,zproj = (28,36) if p==3 else (36,28)
    def index(P):
        points = list(zip(P[21],P[yproj],P[zproj]))
        rows,cols = defaultdict(set),defaultdict(set)
        for x,y,z in points:
            if x:
                rows[x].add(y)
                cols[y].add(x)
        for y in P[yproj]:
            cols[y]  # include degree zero
        return points,rows,cols
    left,R,C = index(g)
    right,S,D = index(h)
    lookup = {v:i for i,v in enumerate(right)}
    assert len(lookup)==len(right)
    X = dict(zip(sorted(R),sorted(S),strict=True))
    Z = dict(zip(sorted(set(g[zproj])),sorted(set(h[zproj])),strict=True))
    def ymap(A,B):
        def reps(P,E,T):
            return sorted((len(T[y]),y) for y in E
                          if y and all(y<P[t][y] for t in range(2,p)))
        Y = {0:0}
        for (i,y),(j,v) in zip(reps(g,A,C),reps(h,B,D),strict=True):
            if not by_row:
                assert i==j
            for t in range(1,p):
                Y[g[t][y]] = h[t][v]
        return Y
    Y = ymap(C,D)
    if by_row:
        local = {x:ymap(R[x],S[X[x]]) for x in R}
    else:
        local = {y:dict(zip(sorted(C[y]),sorted(D[Y[y]]),strict=True)) for y in C}
    def send(x,y,z):
        if not x:
            return 0,Y[y],Z[z]
        if by_row:
            return X[x],local[x][y],Z[z]
        return local[y][x],Y[y],Z[z]
    image = [lookup[send(*v)] for v in left]
    assert sorted(image)==list(range(len(left)))
    return {t for t in range(42) if all(image[a]==h[t][b] for a,b in zip(g[t],image))}


def test_pairs(g,h,invert,dim,p,q):
    X = {t for t in range(42) if t%2 and not t%p}
    Y = {t for t in range(42) if not t%2 and t%p}
    all_t = set(range(42))
    assert match(g,h,True,p)==all_t-Y and match(g,h,False,p)==all_t-X
    def distinct(a,b):
        rows = defaultdict(set)
        for x,y in zip(a,b):
            rows[x].add(y)
        return len(set(map(frozenset,rows.values())))
    for t,u in product(X,Y):
        extra = q if t%q and u%q else 1
        assert distinct(g[t],g[u])==(p+extra if invert else (p+1)*extra)
        assert distinct(h[t],h[u])==(p**dim+extra if invert else (p**dim+1)*extra)
    assert len(X)*len(Y)==(98 if p==3 else 54)
    print(len(X)*len(Y),'separating pairs,',861-len(X)*len(Y),'matched')


def compare(dim,q,invert=False,p=3):
    g,h = maps(p,q,False,invert,dim),maps(p,q,True,invert,dim)
    assert all(signature(a)==signature(b) for a,b in zip(g,h))
    if q>1:
        test_pairs(g,h,invert,dim,p,q)
    s,t = (3,4) if q==1 else (21,28 if p==3 else 36)
    for system,n in ((g,p),(h,p**dim)):
        rows = defaultdict(set)
        for x,y in zip(system[s],system[t]):
            rows[x].add(y)
        assert rows[0]==set(system[t]) and len(rows[0])==p**(2*dim+1)
        del rows[0]
        assert len(rows)==p**(dim+1)*(q if invert else 1) and all(len(r)==p**dim for r in rows.values())
        classes = Counter(map(frozenset,rows.values()))
        assert sorted(classes.values())==[len(rows)//n]*n
        print(len(system[0]),'elements,',len(system),'residues,',(s,t),
              'distinct active rows',len(classes),'multiplicity',len(rows)//n)
