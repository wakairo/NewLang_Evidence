"""count.py NEWLANGC: the parser of p2.nl and p3.nl (without the decoder, which is the same).
1. Where a number and a text come together: a function that gets both, a call that passes
   both, an element or a cut at a number that is not a constant.
2. Every early answer, changed one at a time (Partial to Wrong, anything else to Partial; a
   number to number + 1000 is not tried). If compare.c still agrees, the answer was never
   given in the comparison: a branch for what can not happen, or one that changes nothing."""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
N = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(H, '../../full-move/pico'); W = tempfile.mkdtemp()
def args(s, i):
    d, a, out = 0, i + 1, []
    for j in range(i, len(s)):
        if s[j] in '([{': d += 1
        if s[j] in ')]}':
            d -= 1
            if d == 0: return [x.strip() for x in out + [s[a:j]]]
        if s[j] == ',' and d == 1: out.append(s[a:j]); a = j + 1
LIMIT = {'last_len', 'max_headers', 'n', 'size'}
def parser(s): i = s.index('fn is_blank'); return i, s.index('// ---- From C.')
for f in [P + '/p2.nl', H + '/p3.nl']:
    s = open(f).read(); a, b = parser(s)
    t = re.sub(r'(?<=\w),(?=\w)', ';', re.sub(r'//[^\n]*', '', s[a:b]))
    fn = {m[1]: (args(t, m.end() - 1), m[0]) for m in re.finditer(r'fn (\w+)\(', t)}
    body = {m[1]: m[0] for m in re.finditer(r'fn (\w+)\(.*?(?=\nfn |\Z)', t, re.S)}
    both = [n for n, (p, _) in fn.items() if any('span<' in x for x in p) and any(x.endswith(': usize') and x.split(':')[0] not in LIMIT for x in p)]
    take = passed = 0; where = []
    for n, x in body.items():
        x = x[x.index('{'):]
        for m in re.finditer(r'\b(\w+)\(', x):
            g = args(x, m.end() - 1)
            if m[1] in ('element', 'subspan') and not g[0].startswith('array_span') and not re.fullmatch(r'usize\(\d+\)', g[1]): take += 1
            if m[1] in both and not re.fullmatch(r'usize\(\d+\)', g[1]): passed += 1; where.append(n)
    print(f'{os.path.basename(f)}: {len([l for l in t.split(chr(10)) if l.strip()])} lines, {len(fn)} functions; get a text and a place in it: {len(both)} ({", ".join(both)}); calls that pass both: {passed}; elements and cuts at a number: {take}')
def run(name, s):
    d = tempfile.mkdtemp(dir=W); open(d + '/x.nl', 'w').write(s)
    if subprocess.run([N, '--emit-c-library', d + '/pank', d + '/x.nl', '--c-header', P + '/phr_out.h'], capture_output=True).returncode: return name, 'refused'
    open(d + '/lib.c', 'w').write(f'#include "{P}/entry_p2.c"\n#include "pank.c"\n#include "pank_extern.c"\n')
    r = subprocess.run(['clang', '-std=gnu17', '-O1', '-w', '-I' + d, '-I' + P, '-I' + P + '/upstream', P + '/compare.c', P + '/original.c', d + '/lib.c', '-o', d + '/c'], capture_output=True, text=True); assert r.returncode == 0, r.stderr
    try: r = subprocess.run([d + '/c'], capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired: return name, 'seen'
    return name, 'NOT SEEN' if r.returncode == 0 else 'seen'
for f in [P + '/p2.nl', H + '/p3.nl']:
    s = open(f).read(); a, b = parser(s); jobs = []
    for m in re.finditer(r'return ([^;{}]+);', s[a:b]):
        v = m[1]
        new = 'Step::Wrong' if v == 'Step::Partial' else 'Step::Partial' if v.startswith('Step::') else {'false': 'true', 'true': 'false', 'i32(-1)': 'i32(3)'}.get(v)
        if new is None: continue
        i = a + m.start(); line = s[:i].count('\n') + 1
        jobs.append((f'{line}: {s.split(chr(10))[line - 1].strip()[:110]} [{m[0]}]', s[:i] + f'return {new};' + s[a + m.end():]))
    with ThreadPoolExecutor(4) as x: got = list(x.map(lambda j: run(*j), jobs))
    print(f'{os.path.basename(f)}: {len(got)} early answers changed, {sum(g == "seen" for _, g in got)} seen by the comparison')
    for n, g in got:
        if g != 'seen': print('  ', g, n)
