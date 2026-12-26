#!/usr/bin/env python3
"""run.py cc [cc ...]: cost of reading and writing the fields of a C struct through helpers of C."""
import os, random, re, statistics as st, subprocess, sys, tempfile
from pathlib import Path
here = Path(__file__).resolve().parent; os.chdir(here); tmp = Path(tempfile.mkdtemp()); r = random.Random(5)
F = {'C, fields directly': (['direct.c'], []), 'C, helpers in another file': (['direct.c', 'helpers.c'], ['-DHELPERS']),
     'Pank now': (['check/field.c', 'check/field_extern.c'], []), 'Pank LTO': (['check/field.c', 'check/field_extern.c'], ['-flto']),
     'Pank one file': (['check/one.c'], []),
     'Pank assume now': (['assume/field.c', 'assume/field_extern.c'], []), 'Pank assume LTO': (['assume/field.c', 'assume/field_extern.c'], ['-flto']),
     'Pank assume one file': (['assume/one.c'], []), 'C, fields directly LTO': (['direct.c'], ['-flto'])}
W = [('read_inside', 4096, 4000), ('read_outside', 4096, 4000), ('read_outside', 16, 400000),
     ('write_inside', 4096, 4000), ('write_outside', 4096, 4000), ('write_outside', 16, 400000), ('grant', 1, 4000000)]
for cc in sys.argv[1:]:
    exe = {}
    for i, (name, (files, flags)) in enumerate(F.items()):
        objs = []
        for j, f in enumerate([*files, 'host.c']):
            o = tmp/f'{cc}{i}{j}.o'; objs.append(o)
            subprocess.run([cc, '-O3', '-std=gnu17', '-I.', *flags, '-c', f, '-o', o], check=True)
        exe[name] = tmp/f'{cc}{i}'
        subprocess.run([cc, '-O3', *flags, *objs, '-o', exe[name]], check=True)
    for w, n, calls in W:
        t = {k: [] for k in F}; out = set(); order = list(F)
        for _ in range(21):
            r.shuffle(order)
            for k in order:
                q = subprocess.run(['taskset', '-c', '1', exe[k], w, str(n), str(calls)], capture_output=True, text=True, check=True)
                t[k].append(float(q.stderr)); out.add(q.stdout)
        assert len(out) == 1, (w, out)
        def ir(k, c): return int(re.search(r'Collected : (\d+)', subprocess.run(['valgrind', '--tool=callgrind', '--callgrind-out-file=/dev/null', exe[k], w, str(n), str(c)], capture_output=True, text=True).stderr)[1])
        base = 'C, fields directly'
        unit = f'{n} characters' if w != 'grant' else 'one item'
        print(f'\n{cc} {w}, {unit} a call')
        for k in F:
            q = st.quantiles([a / b for a, b in zip(t[k], t[base])], n=4)
            print(f'  {k:28}{st.median(t[k]):10.2f} ns  {q[1]:6.2f} [{q[0]:.2f}, {q[2]:.2f}]  {(ir(k, 300) - ir(k, 100)) / 200 / n:8.2f} instr/item')
