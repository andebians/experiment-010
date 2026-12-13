"""Check the two order-2058 groups in the sharpness example by repeated multiplication."""
from collections import Counter
from itertools import product
from graphs import signature


def powers(delta):
    points = list(product(range(7),range(7),range(7),range(3),range(2)))
    num = {x:i for i,x in enumerate(points)}
    def mul(x,y):
        a,b,w,j,h = x
        c,d,z,k,i = y
        return ((a+c)%7,(b+2**j*d)%7,(w+2**j*(z+delta*a*d))%7,
                (j+k)%3,(h+i)%2)
    row = [0]*len(points)
    P = []
    for _ in range(42):
        P.append(row)
        row = [num[mul(points[r],x)] for r,x in zip(row,points)]
    assert not any(row) and all(any(P[d]) for d in (6,14,21))
    return P


def verify_example():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    g,h = powers(0),powers(1)
    def hist(P,t):
        return Counter(Counter(P[t]).values())
    for t in (2,14):
        assert signature(g[t])==signature(h[t])
    assert hist(g,14)==hist(h,14)=={686:1,14:98}
    assert hist(g,3)=={99:14,1:672}
    assert hist(h,3)=={99:2,15:84,1:600}
    assert signature(g[3])!=signature(h[3])
    print(len(g[0]),hist(g,3),hist(h,3))
