#!/usr/bin/env python3
"""pure.py cc input: loops written wholly in Pank against the same loops in C.
ns and instructions a character, stack of the function, static data, heap calls."""
import os, random, re, statistics as st, subprocess, sys, tempfile
from pathlib import Path
cc, inp = sys.argv[1:]; here = Path(__file__).resolve().parent; tmp = Path(tempfile.mkdtemp())
L = {'table lookup in the loop (wc)': ('WC', '', {'C': 'c/wcrun.c', 'C, tests as in Pank': 'c/wcrunifa.c', 'same + the condition': 'c/wcrunif.c', 'Pank': 'var/wcrun.c', 'Pank, no check (what if)': 'var/wcrun.none.c', 'Pank, promise + assume': 'var/wcruna.c'}),
     'a function call for each character (wc)': ('WC', 'INNER', {'C': 'c/wccall.c', 'Pank': 'var/wccall.c', 'Pank, promise + assume': 'var/wccalla.c'}),
     'count a run (fold)': ('FOLD', '', {'C': 'c/foldrun.c', 'Pank': 'var/foldrun.c', 'Pank, no check (what if)': 'var/foldrun.none.c'}),
     'a function call for each character (fold)': ('FOLD', 'INNER', {'C': 'c/foldcall.c', 'Pank': 'var/foldcall.c', 'Pank, promise + assume': 'var/foldcalla.c'})}
# fold text: one long run of letters, so that the loop does not stop at each line
data = open(inp, 'rb').read(); one = tmp/'one'; one.write_bytes(bytes(c for c in data if 32 <= c < 127))
r = random.Random(3)
print(cc)
for title, (kind, inner, vs) in L.items():
    exe = {}; f = inp if kind == 'WC' else one
    for i, (v, c) in enumerate(vs.items()):
        o = tmp/f'{kind}{inner}{i}'
        subprocess.run([cc, '-O3', '-std=gnu17', '-I', here/'var', '-fstack-usage', '-c', here/c, '-o', f'{o}.o'], check=True, stderr=subprocess.DEVNULL)
        subprocess.run([cc, '-O3', '-std=gnu17', f'-D{kind}', *(['-DINNER'] if inner else []), here/'pure.c', f'{o}.o', '-o', o], check=True)
        exe[v] = o
    t = {v: [] for v in vs}; outs = set(); vals = list(vs)
    for _ in range(25):
        r.shuffle(vals)
        for v in vals:
            q = subprocess.run(['taskset', '-c', '1', exe[v], f, '10'], capture_output=True, text=True, check=True); t[v].append(float(q.stderr)); outs.add(q.stdout)
    assert len(outs) == 1, outs
    print(f'\n{title}')
    for v in vs:
        def ir(n): return int(re.search(r'Collected : (\d+)', subprocess.run(['valgrind', '--tool=callgrind', '--callgrind-out-file=/dev/null', exe[v], f, str(n)], capture_output=True, text=True).stderr)[1])
        per = (ir(2) - ir(1)) / os.path.getsize(f)
        su = max(int(l.split('\t')[1]) for l in open(f'{exe[v]}.su') if 'refuse' not in l)
        size = subprocess.run(['size', '-A', f'{exe[v]}.o'], capture_output=True, text=True).stdout
        d = sum(int(m[1]) for m in re.finditer(r'^\.(?:data|bss)\S*\s+(\d+)', size, re.M))
        und = subprocess.run(['nm', '-u', f'{exe[v]}.o'], capture_output=True, text=True).stdout
        q = st.quantiles([a / b for a, b in zip(t[v], t['C'])], n=4)
        print(f'  {v:24} {st.median(t[v]):5.2f} ns  {q[1]:.2f} [{q[0]:.2f}, {q[2]:.2f}]  {per:6.2f} instr  stack {su:3} B  static {d} B  heap {"malloc" in und}')
