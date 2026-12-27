"""stop.py NEWLANGC PICOTEST: the 10 branches of P2 for what can not happen, as they are and as
asserts that stop. The branches are those of full-move/pico/causes.py; p2.nl is not changed.
1. Speed: times against C. 2. A wrong number is planted in p2.nl, one at a time: who sees it?"""
import re, subprocess, sys, tempfile, os
from concurrent.futures import ThreadPoolExecutor
N = os.path.abspath(sys.argv[1]); W = tempfile.mkdtemp()
H = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../../full-move/pico')
S = open(f'{H}/p2.nl').read()
src = open(f'{H}/causes.py').read(); g = {}
exec(src[src.index('B = {'):src.index('def sh(')], g); B = g['B']
def asserts(s):
    for a, b, _ in B.values():
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    return s
def sh(*a, t=120):
    try: return subprocess.run(a, capture_output=True, text=True, timeout=t)
    except subprocess.TimeoutExpired: return None
def make(s, d, *o):
    os.makedirs(d, exist_ok=True); open(d + '/x.nl', 'w').write(s)
    r = sh(N, *o, '--emit-c-library', d + '/pank', d + '/x.nl', '--c-header', H + '/phr_out.h')
    open(d + '/lib.c', 'w').write(f'#include "{H}/entry_p2.c"\n#include "pank.c"\n#include "pank_extern.c"\n')
    return r.returncode, r.stderr.strip().replace(d, '')[:150]
F = ['-std=gnu17', '-w', '-I' + H, '-I' + H + '/upstream']
def speed():
    V = [('as it is', S, []), ('as asserts, tested', asserts(S), []), ('as asserts, assumed', asserts(S), ['--contracts=assume'])]
    for i, (n, s, o) in enumerate(V):
        code, e = make(s, f'{W}/v{i}', *o); assert code == 0, e
    for cc in ['gcc-14', 'clang']:
        exe = []
        for i, (n, _, _) in enumerate(V):
            x = f'{W}/v{i}'
            r = sh(cc, *F, '-O3', '-I' + x, H + '/speed.c', H + '/original.c', x + '/lib.c', '-o', x + '/s'); assert r.returncode == 0, r.stderr
            exe.append((n, x + '/s', []))
        for _ in range(7):
            for n, x, got in exe: got.append([float(v) for v in re.findall(r'([\d.]+) \(C', sh(x).stdout)])
        for n, x, got in exe:
            print(cc, '|', n, '|', ' '.join(f'{sorted(v)[3]:.2f}' for v in zip(*got)), '| lowest to highest', ' '.join(f'{min(v):.2f}-{max(v):.2f}' for v in zip(*got)), flush=True)
def one(job):
    i, name, s = job; d = f'{W}/m{i}'
    code, e = make(s, d)
    if code: return name, 'refused'
    if sh('clang', *F, '-O1', '-I' + d, H + '/compare.c', H + '/original.c', d + '/lib.c', '-o', d + '/c').returncode: return name, 'C error'
    r = sh(d + '/c', t=60)
    if r is None: return name, 'no end'
    if 'assertion failed' in r.stderr: return name, 'stops at an assert'
    return name, 'same as C' if r.returncode == 0 else 'wrong answer or crash' if r.returncode < 0 else 'wrong answer'
def plant():
    A = asserts(S); marks = [m for m in re.finditer(r'(?<=usize\()\d+(?=\))', re.sub(r'//[^\n]*', lambda m: ' ' * len(m[0]), S))]
    keep = [b for b, _, _ in B.values()]
    jobs = []
    for m in marks:
        if any(S.index(b) <= m.start() < S.index(b) + len(b) for b in keep): continue
        s = S[:m.start()] + str(int(m[0]) + 1) + S[m.end():]; line = S.count('\n', 0, m.start()) + 1
        for kind, f in (('as it is', lambda x: x), ('as asserts', asserts)): jobs.append((len(jobs), (line, m.start(), kind), f(s)))
    with ThreadPoolExecutor(os.cpu_count()) as p: got = dict(p.map(one, jobs))
    pair = {}
    for (l, at, k), v in got.items(): pair.setdefault((l, at), {})[k] = v
    from collections import Counter
    for (l, at), v in sorted(pair.items()): print(f'line {l}: {v["as it is"]} | {v["as asserts"]}')
    for (a, b), n in Counter((v['as it is'], v['as asserts']) for v in pair.values()).most_common(): print(f'{n:3d}  {a}  ->  {b}')
{'speed': speed, 'plant': plant}[sys.argv[2]]()
