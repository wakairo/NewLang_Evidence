#!/usr/bin/env python3
"""Check cost against owners carried by a sum, paths, and unrelated facts (#2533).

usage: owners.py NEWLANGC...   (copies made by instrument.py; the name of the build directory labels the rows)"""
import json, os, re, subprocess, sys, tempfile
H = 'HeapArray<u8>'
SUM = f'sum Ans {{ Bare, With({H}), }}\n'
END = 'fn main() -> unit { unit }\n'

def close(i, kind):
    e, f = ('Ans::Bare', 'Ans::With') if kind == 'sum' else ('None', 'Some')
    return f'match r{i} {{ {e.split("::")[-1]} => {{ unit }}, {f.split("::")[-1]}(k) => {{ release_heap(k) }}, }}; '

def carried(kind, i, cond):
    t, e, f = ('Ans', 'Bare', 'With') if kind == 'sum' else (f'Option<{H}>', 'None', 'Some')
    return f' let r{i} = if ({cond}) {{ release_heap(a{i}); {t}::{e} }} else {{ {t}::{f}(a{i}) }};\n'

def fresh(kind, n, choices=0, returns=0, facts=0, own=False):
    """n arrays allocated in turn (each failure releases the earlier ones: the source grows with n squared), then n sums"""
    o, undo = '', ''
    for i in range(n):
        o += f' let a{i} = match try_heap_array<u8>(n) {{ None => {{ {undo}return unit; }}, Some(g) => {{ g }}, }};\n'
        undo = f'release_heap(a{i}); ' + undo
    return (SUM if kind == 'sum' else '') + 'fn f(n: usize, c: bool) -> unit {\n' + o + tail(kind, n, choices, returns, facts, own)

def given(kind, n, choices=0, returns=0, facts=0, own=False):
    """n arrays that come as parameters, then n sums"""
    p = ', '.join(f'a{i}: {H}' for i in range(n))
    return (SUM if kind == 'sum' else '') + f'fn f({p}, n: usize, c: bool) -> unit {{\n' + tail(kind, n, choices, returns, facts, own)

def tail(kind, n, choices, returns, facts, own):
    o = ''.join(f' let u{i} = if (n < usize({i + 9})) {{ n + usize({i}) }} else {{ usize({i}) }};\n' for i in range(facts))
    o += ''.join(carried(kind, i, f'n == usize({i})' if own else 'c') for i in range(n))
    o += ''.join(f' let w{i} = if (n < usize({i + 100})) {{ usize({i}) }} else {{ usize(0) }};\n' for i in range(choices))
    every = ''.join(close(i, kind) for i in range(n))
    o += ''.join(f' if (n == usize({i + 200})) {{ {every}return unit; }} else {{ unit }};\n' for i in range(returns))
    return o + ' ' + every + '\n unit }\n' + END

def asked(kind, n, facts=0, wrong=False):
    """a question that joins two arms, asked after n sums and unrelated facts"""
    s = given(kind, n, facts=facts)
    q = ' let y = if (c) { n / usize(2) } else { n / usize(4) };\n let z = ' + ('y - n' if wrong else 'n - y') + ';\n'
    return s.replace('\n unit }\n', '\n' + q + ' unit }\n')

N = (1, 2, 4, 8, 16, 32)
AXES = [('allocated here, one condition', lambda n: fresh(K, n), N),
        ('allocated here, own conditions', lambda n: fresh(K, n, own=True), N),
        ('parameters, one condition', lambda n: given(K, n), N),
        ('parameters, own conditions', lambda n: given(K, n, own=True), N),
        ('4 sums, choices', lambda n: given(K, 4, choices=n), (0,) + N),
        ('16 sums, choices', lambda n: given(K, 16, choices=n), (0,) + N),
        ('4 sums, early returns', lambda n: given(K, 4, returns=n), (0,) + N),
        ('16 sums, early returns', lambda n: given(K, 16, returns=n), (0,) + N),
        ('4 sums, unrelated facts', lambda n: given(K, 4, facts=n), (0,) + N),
        ('16 sums, unrelated facts', lambda n: given(K, 16, facts=n), (0,) + N),
        ('sums before a question, accepted', lambda n: asked(K, n), N),
        ('sums before a question, refused', lambda n: asked(K, n, wrong=True), N),
        ('4 sums, unrelated facts before a question, accepted', lambda n: asked(K, 4, n), (0,) + N),
        ('4 sums, unrelated facts before a question, refused', lambda n: asked(K, 4, n, True), (0,) + N)]
if os.environ.get('ONLY'): AXES = [a for a in AXES if os.environ['ONLY'] in a[0]]

def run(cc, source):
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.nl', 'w').write(source)
        best = None
        for _ in range(3):
            if os.path.exists(d + '/o'): os.remove(d + '/o')
            r = subprocess.run([cc, '--check', d + '/a.nl'], env={**os.environ, 'NLM': '2', 'NLM_OUT': d + '/o'}, capture_output=True, text=True)
            o = json.load(open(d + '/o'))
            best = o if best is None or o['total'] < best['total'] else best
    return best, 'accepted' if r.returncode == 0 else (re.findall(r'\[([A-Z0-9-]+)\]', r.stderr + r.stdout) or ['?'])[0], (r.stderr.split('\n')[0])[-150:]

if __name__ == '__main__':
    print('| compiler | kind | axis | size | bytes | ms | verdict | states | inquiries | joins | worlds cloned | cloned MB | sealed MB | search % | clone % |\n|' + ' --- |' * 15)
    for cc in sys.argv[1:]:
        for K in ('sum', 'option'):
            for name, make, sizes in AXES:
                for n in sizes:
                    s = make(n); o, v, _ = run(cc, s); t = o['total']
                    print('|', ' | '.join(map(str, (os.path.basename(os.path.dirname(cc)), K, name, n, len(s), '%.1f' % (t / 2.3179e6), v, sum(o['states']), o['inquiries'], o['joins'], o.get('clones', '?'), '%.1f' % (o.get('clone_bytes', 0) / 1e6), '%.1f' % (o.get('seal_bytes', 0) / 1e6), round(100 * sum(o['ticks']) / t), round(100 * o.get('clone_ticks', 0) / t)))), '|', flush=True)
