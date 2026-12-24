"""F #2480: M's `join`, `unlink`, `insert_after`, `try_remove`, written again from the posted source.
Runs them from EVERY state with K (a.next == b <=> b.prev == a) on 1..5 nodes, for every argument, None included.
Also: does a link written outside `join`, or a forged initial link, make the author's condition false?"""
import itertools, collections
def states(n):
    for nx in itertools.product([None, *range(n)], repeat=n):
        used = [t for t in nx if t is not None]
        if len(used) != len(set(used)): continue
        pv = [None] * n
        for a, b in enumerate(nx):
            if b is not None: pv[b] = a
        yield list(nx), pv
def K(nx, pv): r = range(len(nx)); return all((nx[a] == b) == (pv[b] == a) for a in r for b in r)
def join(nx, pv, a, b):
    if a is not None:
        old = nx[a]
        if old is not None: pv[old] = None
        nx[a] = b
    if b is not None:
        old = pv[b]
        if old is not None: nx[old] = None
        pv[b] = a
def unlink(nx, pv, e): join(nx, pv, pv[e], nx[e])
def insert_after(nx, pv, p):
    nx.append(None); pv.append(None); e = len(nx) - 1; n = nx[p]; join(nx, pv, e, n); join(nx, pv, p, e)
def alone(nx, pv, x): return nx[x] is None and pv[x] is None
def pointed(nx, pv, x): return x in nx or x in pv
r = collections.Counter()
for n in range(1, 6):
    for nx, pv in states(n):
        for x in range(n):
            r['states x node'] += 1
            r['released while a link points at it'] += alone(nx, pv, x) and pointed(nx, pv, x)
            i, j = nx[:], pv[:]; insert_after(i, j, x); r['insert_after breaks K'] += not K(i, j)
            i, j = nx[:], pv[:]; unlink(i, j, x); r['unlink breaks K'] += not K(i, j)
            r['x still linked after unlink'] += not alone(i, j, x)
            r['  of these, x linked at both sides'] += (not alone(i, j, x)) and nx[x] is not None and pv[x] is not None
            for t in range(n):
                i, j = nx[:], pv[:]; i[t] = x
                r['outside write: released while pointed at'] += alone(i, j, x) and pointed(i, j, x)
        for a in [None, *range(n)]:
            for b in [None, *range(n)]:
                i, j = nx[:], pv[:]; join(i, j, a, b); r['join calls'] += 1; r['join breaks K'] += not K(i, j)
for k, v in r.items(): print(f'{v:8d}  {k}')
