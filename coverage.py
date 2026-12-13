"""Reconstruct Theorem B graphs from just two maps and an integer."""
from collections import Counter
from random import Random
from systems import orders,read


def decode(proj,L,w):
    # No point names, order data or other powers are supplied.
    u,face = set(proj),set(L)
    identity, = u & face
    fixed = {x for x in face if L[x]==x}
    moving = face-fixed
    if len(moving)==w-1:
        kind = 'empty'
    elif len(moving)==len(fixed)*(w-1):
        kind = 'full'
    else:
        return None
    neighbours = {x:set() for x in face}
    for a,b in zip(proj,L):
        neighbours[L[b]].add(a)
    def counts(side):
        return Counter(frozenset(neighbours[x]) for x in side)
    fixed_types = counts(fixed)
    moving_types = counts(moving)
    # Every true third-axis type occurs among moving columns (second point 1).
    recovered = Counter()
    for S in sorted(moving_types,key=len,reverse=True):
        b = sum(k for R,k in moving_types.items() if S<=R)
        a = sum(k for R,k in fixed_types.items() if S<=R)
        if kind=='full':
            assert a and b%a==0
            b //= a
        b -= sum(k for R,k in recovered.items() if S<R)
        assert b>=0
        if b:
            recovered[S] = b
    assert sum(recovered.values())==w-1
    return kind,identity,u,fixed,{x:neighbours[x] for x in fixed},recovered


def check(g,idx,rng):
    i,j,k = idx
    P = (21,28,36)
    a = g.power(P[i])
    b = g.power((P[j]-P[k])%42)
    labels = list(range(len(a)))
    rng.shuffle(labels)
    def rename(row):
        R = [None]*len(row)
        for x,y in enumerate(row):
            R[labels[x]] = labels[y]
        return R
    result = decode(rename(a),rename(b),len(set(g.power(P[k]))))
    # Only now consult the actual graph. Compare all three labelled relations,
    # allowing an arbitrary permutation within each recovered third-axis type.
    U,V,W = [g.axes[t] for t in idx]
    edges = sum(len(g.adj[v]&W) for v in V)
    expected = 'empty' if not edges else 'full' if edges==len(V)*len(W) else None
    if result is None:
        assert expected is None
        return None
    kind,zero,first,second,columns,rest = result
    assert kind==expected and zero==labels[g.zero]
    assert first=={labels[x] for x in U}|{zero}
    assert second=={labels[x] for x in V}|{zero} and columns[zero]==first
    def profile(x):
        return frozenset({labels[y] for y in g.adj[x]&U}|{zero})
    assert all(columns[labels[x]]==profile(x) for x in V)
    assert rest==Counter(profile(x) for x in W)
    return kind
