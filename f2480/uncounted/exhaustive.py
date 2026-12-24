"""F #2480, uncounted version: M's insert_after and unlink, run from EVERY state that satisfies
K: a.next == b  <=>  b.prev == a   (rings, self loops and several lists included), for every argument.
Checks: (1) insert_after leaves K. (2) after unlink(x) no OTHER node links to x. (3) K holds for the rest.
Then the four unlink faults (S1..S4 as they apply here) and one outside write, to see the condition fail."""
import itertools, collections
def states(n):
    for nx in itertools.product([None, *range(n)], repeat=n):
        used = [t for t in nx if t is not None]
        if len(used) != len(set(used)): continue
        pv = [None] * n
        for a, b in enumerate(nx):
            if b is not None: pv[b] = a
        yield list(nx), pv
def K(nx, pv, alive):
    return all((nx[a] == b) == (pv[b] == a) for a in alive for b in alive) and \
        all(t is None or t in alive for a in alive for t in (nx[a], pv[a]))
def insert_after(nx, pv, p):
    nx.append(None); pv.append(None); e = len(nx) - 1; after = nx[p]
    pv[e] = p; nx[e] = after; nx[p] = e
    if after is not None: pv[after] = e
def unlink(nx, pv, e, skip=()):
    n, p = nx[e], pv[e]
    if 'clear' not in skip: nx[e] = None; pv[e] = None
    if p is not None and 'prev side' not in skip: nx[p] = n
    if n is not None and 'next side' not in skip: pv[n] = p
def others(nx, pv, x): return [a for a in range(len(nx)) if a != x and x in (nx[a], pv[a])]
r = collections.Counter()
for n in range(1, 7):
    for nx, pv in states(n):
        for a in range(n):
            i, j = nx[:], pv[:]; insert_after(i, j, a); r['insert_after calls'] += 1
            r['insert_after breaks K'] += not K(i, j, range(n + 1))
            i, j = nx[:], pv[:]; unlink(i, j, a); r['unlink calls'] += 1
            r['condition false at release'] += bool(others(i, j, a))
            r['K broken for the rest'] += not K(i, j, [b for b in range(n) if b != a])
            r['only x links to itself'] += a in (i[a], j[a])
            for s in ('prev side', 'next side'):
                i, j = nx[:], pv[:]; unlink(i, j, a, (s,)); r[f'fault, {s} forgotten: condition false'] += bool(others(i, j, a))
            for t in range(n):
                i, j = nx[:], pv[:]; i[t] = a; unlink(i, j, a); r['one outside write to next: condition false'] += bool(others(i, j, a))
for k, v in r.items(): print(f'{v:8d}  {k}')
