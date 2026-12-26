#!/usr/bin/env python3
"""swapfuzz.py SEED COUNT NEWLANGC [NEWLANGC ...]: loopfuzz.py (#2517) with loops whose two states change places (#2528).

The same programs and the same truth (all 65,536 pairs of values); only the choice of the next states differs: most ways to go on pass (o, m), or
one of the two in the place of the other. loopfuzz.py makes that by chance in a few programs of a hundred."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cycle12-loops'))
import loopfuzz as L  # noqa: E402
_leaf = L.G.leaf


def leaf(s, names):
    if s.r.random() > .65:
        return _leaf(s, names)
    a, b = s.r.choice((('o', 'm'), ('o', 'm'), ('o', 'm'), ('o', 'o'), ('m', 'm'), ('o', s.term(names)), (s.term(names), 'm')))
    return f'continue(i + u8(1), {a}, {b});', lambda e, live, out: out['go'].append((live, s.val(a, e), s.val(b, e)))


L.G.leaf = leaf
if __name__ == '__main__':
    exec(compile(open(L.__file__).read().split("if __name__ == '__main__':")[1].replace('\n    ', '\n'), 'main', 'exec'), vars(L))
