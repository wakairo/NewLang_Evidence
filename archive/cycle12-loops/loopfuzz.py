#!/usr/bin/env python3
"""loopfuzz.py SEED COUNT NEWLANGC [NEWLANGC ...]: random loops over two u8 values (#2517, 2). About 100 programs a second.

A random function of x and y: facts before the loop, a loop with a counter and two states, random ways to go on and to leave, operations in the
body, and operations after the loop under random conditions, also inside an arm. No call: only the definition can be refused.
The truth is found by running all 65,536 pairs of values: an addition or subtraction that overflows for some pair must be refused."""
import collections
import json
import os
import random
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

X, Y = [a.astype(np.int64) for a in np.meshgrid(np.arange(256), np.arange(256))]
CMP = {'<': np.less, '<=': np.less_equal, '>': np.greater, '>=': np.greater_equal, '==': np.equal, '!=': np.not_equal}


class G:
    """Builds the text and, next to it, a function that runs it on all values at once. run(env, live) -> live after it; env: name -> array."""

    def __init__(s, r):
        s.r, s.n = r, 0
        s.bad = np.zeros(X.shape, bool)

    def term(s, names):
        k = s.r.random()
        return s.r.choice(names) if k < .75 else 'u8(%d)' % s.r.choice((0, 1, 3, 8))

    @staticmethod
    def val(t, env):
        return env[t] if t in env else np.full(X.shape, int(t[3:-1]))

    def cond(s, names):
        a, b, o = s.r.choice(names), s.term(names), s.r.choice(('<', '<=', '<', '<=', '>', '>=', '==', '!='))
        while a == b:
            b = s.term(names)
        return f'({a} {o} {b})', lambda e: CMP[o](s.val(a, e), s.val(b, e))

    def op(s, names):
        """let zN = a - b; or a + b;"""
        a, b, o = s.term(names), s.r.choice(names), s.r.choice('---+')
        s.n += 1
        z = f'z{s.n}'

        def run(e, live):
            v = s.val(a, e) - s.val(b, e) if o == '-' else s.val(a, e) + s.val(b, e)
            s.bad |= live & ((v < 0) | (v > 255))
            e[z] = np.clip(v, 0, 255)
            return live
        return f'let {z} = {a} {o} {b}; ', run, z

    def guarded(s, names):
        """an operation, bare or under a condition, as a statement"""
        t, f, _ = s.op(names)
        if s.r.random() < .45:
            return t, f
        c, m = s.cond(names)
        flip = s.r.random() < .3

        def run(e, live):
            k = m(e)
            f(dict(e), live & (~k if flip else k))
            return live
        return (f'if {c} {{ unit }} else {{ {t}unit }}; ' if flip else f'if {c} {{ {t}unit }} else {{ unit }}; '), run

    def leaf(s, names):
        """continue, break or return; e['next'] and e['out'] collect the states"""
        k, pre, f = s.r.random(), '', None
        if s.r.random() < .3:
            pre, f, z = s.op(names)
            names = names + [z, z]
        a, b = s.term(names), s.term(names)
        if s.r.random() < .5:
            a = 'm'
        if s.r.random() < .4:
            b = 'o'

        def run(e, live, out):
            if f:
                e = dict(e)
                f(e, live)
            if k < .62:
                out['go'].append((live, s.val(a, e), s.val(b, e)))
            elif k < .94:
                out['stop'].append((live, s.val(a, e)))
        return pre + (f'continue(i + u8(1), {a}, {b});' if k < .62 else f'break {a};' if k < .94 else 'return u8(0);'), run

    def body(s, names, depth):
        if depth == 0:
            return s.leaf(names)
        t0, f0 = s.guarded(names) if s.r.random() < .35 else ('', None)
        c, m = s.cond(names)
        t1, f1 = s.body(names, s.r.randrange(depth))
        t2, f2 = s.body(names, s.r.randrange(depth))

        def run(e, live, out):
            if f0:
                f0(e, live)
            k = m(e)
            f1(e, live & k, out)
            f2(e, live & ~k, out)
        return f'{t0}if {c} {{ {t1} }} else {{ {t2} }}', run

    def loop(s, names):
        n, a, b = s.r.choice((1, 2, 3)), s.term(names), s.term(names)
        t, f = s.body(names + ['m', 'o'] * 2, s.r.choice((0, 1, 1, 2, 2)))
        last = s.r.choice(('m', 'm', 'm', 'o', s.term(names)))

        def run(e, live):
            m, o, k = s.val(a, e), s.val(b, e), np.zeros(X.shape, np.int64)
            done = np.zeros(X.shape, bool)
            for i in range(n + 1):
                here = {**e, 'm': m, 'o': o}
                out = dict(go=[], stop=[])
                if i < n:
                    f(here, live, out)
                else:
                    out['stop'].append((live, s.val(last, here)))
                for w, v in out['stop']:
                    k = np.where(w, v, k)
                    done |= w
                live = np.zeros(X.shape, bool)
                for w, p, q in out['go']:
                    m, o = np.where(w, p, m), np.where(w, q, o)
                    live |= w
            return k, done
        return f'loop (i = u8(0), m = {a}, o = {b}) {{ if (i < u8({n})) {{ {t} }} else {{ break {last}; }} }}', run

    def program(s):
        names, T, F = ['x', 'y'], [], []
        live = np.ones(X.shape, bool)
        env = {'x': X, 'y': Y}
        for _ in range(s.r.choice((0, 1, 1, 2))):
            c, m = s.cond(names)
            k = s.r.random()
            if k < .5:
                T.append(f'assert{c}; ')
                live = live & m(env)
            elif k < .8:
                T.append(f'if {c} {{ unit }} else {{ return u8(0); }}; ')
                live = live & m(env)
            else:
                d, m2 = s.cond(names)
                T.append(f'if {c} {{ assert{d} }} else {{ unit }}; ')
                live = live & (~m(env) | m2(env))
        for j in range(s.r.choice((1, 1, 1, 2))):
            k = 'kh'[j]
            t, f = s.loop(names)
            if s.r.random() < .35:
                c, m = s.cond(names)
                w = s.term(names)
                g = m(env)
                v, done = f(env, live & g)
                T.append(f'let {k} = if {c} {{ {t} }} else {{ {w} }}; ')
                env[k] = np.where(g, v, s.val(w, env))
                live = done | live & ~g
            else:
                T.append(f'let {k} = {t}; ')
                env[k], live = f(env, live)
            names = names + [k, k]
            if s.r.random() < .4:
                t, f = s.guarded(names)
                T.append(t)
                f(env, live)
        if s.r.random() < .5:  # a relation of the start is asked for in an arm, then the same thing is used where the arm does not hold
            p, q, o = s.r.choice(('x', 'y')), s.r.choice(('x', 'y', 'u8(200)', 'u8(8)')), s.r.choice(('<', '<='))
            m, k = CMP[o](s.val(p, env), s.val(q, env)), s.r.choice([n for n in names if n not in 'xy'])
            v = s.val(q, env) - env[k]
            s.bad |= live & m & (v < 0)
            T.append(f'if ({p} {o} {q}) {{ let w1 = {q} - {k}; unit }} else {{ unit }}; ')
            if s.r.random() < .6:
                s.bad |= live & (v < 0)
                T.append(f'let w2 = {q} - {k}; ')
        t, f = s.guarded(names)
        f(env, live)
        T.append(t)
        return 'fn f(x: u8, y: u8) -> u8 { ' + ''.join(T) + 'u8(0) }\nfn main() -> unit { unit }\n'


def one(a):
    seed, i, C = a
    g = G(random.Random(seed * 1000003 + i))
    t = g.program()
    R = []
    for c in C:
        q = subprocess.run([c, '--check', '/dev/stdin'], input=t, capture_output=True, text=True)
        R.append('accepted' if q.returncode == 0 else 'CRASH' if q.returncode < 0 or 'internal' in q.stderr.lower() else 'refused' if 'error(precision)' in q.stderr or 'INTEGER-ARITHMETIC-RANGE' in q.stderr
                 else 'other: ' + (re.search(r'\[([^]]+)\]', q.stderr) or ['', q.stderr[:40]])[1])
    return 'unsafe' if g.bad.any() else 'safe', R, t


if __name__ == '__main__':
    SEED, N, C = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3:]
    with ProcessPoolExecutor(4) as e:
        Z = list(e.map(one, [(SEED, i, C) for i in range(N)], chunksize=50))
    bad = 0
    for j, c in enumerate(C):
        T = collections.Counter((k, R[j]) for k, R, _ in Z)
        print(c)
        for k, n in sorted(T.items()):
            print('  ', *k, n, sep=' | ')
        W = [t for k, R, t in Z if k == 'unsafe' and R[j] == 'accepted' or R[j] == 'CRASH']
        bad += len(W)
        print(len(W), 'accepted and wrong, or crashed', *W[:3], sep='\n')
    for j in range(1, len(C)):
        L = [t for _, R, t in Z if R[0] == 'accepted' != R[j]]
        print(C[0], 'accepts,', C[j], 'refuses:', len(L), *L[:2])
        if 'LOST' in os.environ:  # all of them, one JSON string a line
            open(os.environ['LOST'], 'a').writelines(json.dumps(t) + '\n' for t in L)
    sys.exit(bad > 0)
