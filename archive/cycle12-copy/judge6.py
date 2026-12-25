"""judge6.py: judge5.py with copy_elements (section 25.6a, Evidence af705b8b). No compiler is used.

The two lengths are compared when the call runs ('length'); the values are read before the first write."""
import os
import sys
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cycle11-heap-array'))
import judge5  # noqa: E402
from judge5 import *  # noqa: F401,F403
_call, _ex = judge5.Static.call, judge5.Run.ex


def call(s, e, env, g, ctl):
    if e[2] != 'copy_elements' or e[2] in s.u.fns:
        return _call(s, e, env, g, ctl)
    p, T = e[1], []
    for a in e[4]:
        t, g = s.ex(a, env, g, ctl)
        T.append(t)
    if len(T) != 2 or T[0][0] != 'span' or T[1][0] != 'span' or T[0][2] != T[1][2]:
        raise judge5.Unsupported(f'copy_elements at {p}: {T}')
    if T[0][1] != 'write':
        raise judge5.Bad('read-only', p)
    return 'unit', g


def ex(s, e, env):
    if e[0] != 'call' or e[2] != 'copy_elements' or e[2] in s.u.fns:
        return _ex(s, e, env)
    d, r = [s.ex(a, env) for a in e[4]]
    if d[3] != r[3]:
        s.err('length', e[1])
    for x in (d, r):
        if type(x[1]) is judge5.Hp and not x[1].live:
            s.err('stale', e[1])
    V = [judge5.cp(r[1][r[2] + i]) for i in range(r[3])]
    for i, v in enumerate(V):
        if type(d[1][d[2] + i]) is list:
            d[1][d[2] + i][:] = v
        else:
            d[1][d[2] + i] = v
    return None


judge5.Static.call, judge5.Run.ex = call, ex
