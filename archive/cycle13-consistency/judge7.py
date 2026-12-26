"""judge5.py (#2509) and judge6.py (copy_elements), with swap, byte, and the marks of an exported function (#2528). No compiler is used.

whole(text, name) runs one function for every argument of a small domain that its parameter types allow, and says what goes wrong for some of them.
That is the answer for the definition: the types are the whole contract of a function (section 8.1), so a wrong operation for one argument makes it wrong."""
import itertools
import os
import re
import sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H + '/../cycle12-copy', H + '/../cycle11-heap-array']
import judge5 as j5  # noqa: E402
import judge6  # noqa: E402,F401
from judge5 import Bad, Run, Static, Unsupported  # noqa: E402

j5.INT['byte'] = 8
_call, _ex = Static.call, Run.ex


def call(s, e, env, g, ctl):
    if e[2] != 'swap':
        return _call(s, e, env, g, ctl)
    p, T = e[1], []
    for a in e[4]:
        t, g = s.ex(a, env, g, ctl)
        T.append(t)
    if len(T) != 2 or T[0][0] != 'ref' or T[1][0] != 'ref' or T[0][2] != T[1][2]:
        raise Unsupported(f'swap at {p}')
    if 'read' in (T[0][1], T[1][1]):
        raise Bad('read-only', p)
    return 'unit', g


def ex(s, e, env):
    if e[0] == 'call' and e[2] == 'swap':
        a, b = [s.ex(x, env) for x in e[4]]
        x, y = [s.ex(('call', e[1], 'read', None, [('done', e[1], r)]), env) for r in (a, b)]
        for r, v in ((a, y), (b, x)):
            s.ex(('call', e[1], 'store', None, [('done', e[1], r), ('done', e[1], v)]), env)
        return None
    if e[0] == 'done':
        return e[2]
    return _ex(s, e, env)


Static.call, Run.ex = call, ex


def plain(text):
    """what the marks of section 31.1 leave: inside Pank an exported function is called like any other"""
    t = re.sub(r'\b(nonnull|cstr) (?=\w+:)', '', text.replace('export(c) ', ''))
    h = re.search(r'struct (\w+) \{[^}]*Option<ptr<\1>>', t)
    if h and 'LiveTail' in t and 'struct LiveTail' not in t:  # section 18.1b: the language gives this type; it stands on line 1, so the lines stay
        t = f'struct LiveTail {{ owned_ptr: ptr<{h[1]}>, owned_allocation: Allocation, owned_domain: LifetimeDomain }} ' + t
    return t


SCALAR = {'bool': (False, True), 'u8': (0, 1, 2, 5, 32, 199, 200, 254, 255), 'byte': (0, 1, 15, 16, 254, 255), 'usize': (0, 1, 2, 3, 4, 5, 2**64 - 1)}


def words(t, n):
    top = (1 << j5.INT[t]) - 1
    W = [[(3 * i + 1) % 7 for i in range(n)], [n - i for i in range(n)], [0] * n, [top] * n, [32 if i % 2 else 5 for i in range(n)], [top if i == 0 else i for i in range(n)]]
    return [list(x) for x in dict.fromkeys(map(tuple, W))]


def domain(t):
    if isinstance(t, str):
        return SCALAR.get(t) or (0, 1, 2, 5, 256, 1000, (1 << j5.INT[t]) - 1)
    if t[0] == 'span':
        return [('span', w, 0, n) for n in range(6) for w in words(t[2], n)]
    if t[0] == 'ref' and t[2][0] == 'arr':
        return [('ref', w, None) for w in words(t[2][1], t[2][2])]
    if t[0] == 'opt':
        return [None] + [('Some', x) for x in domain(t[1])]
    raise Unsupported(t)


def fresh(x):
    if isinstance(x, tuple):
        return tuple(fresh(y) for y in x)
    return list(x) if isinstance(x, list) else x


def unit(text):
    u = j5.P(plain(text)).unit()
    u.watch = None
    s = Static(u)
    s.run()
    return u, s.bad


def one(u, name, args):
    """(result, the arguments after the call) or Bad"""
    a, r = [fresh(x) for x in args], Run(u, [], set())
    return r.fn(name, a, (0, 0)), a


def whole(text, name, cap=6000):
    """-> (number of arguments tried, {(kind, line, col): the first argument that shows it})"""
    u, bad = unit(text)
    E = {(b.kind, *b.pos): 'static' for f, b in bad if f == name}
    A = list(itertools.product(*[domain(t) for _, t in u.fns[name][0]]))
    step = max(1, len(A) // cap)
    n = 0
    if not E:
        for args in A[::step] if step > 1 else A:
            n += 1
            try:
                one(u, name, args)
            except Bad as b:
                E.setdefault((b.kind, *b.pos), repr(args))
    return n, E
