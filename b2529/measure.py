#!/usr/bin/env python3
"""measure.py bin input-file [rounds]: instructions (callgrind) and CPU time of every version.

The time is user + system time of one process on CPU 1 that reads the file five
times. Versions run in a new random order each round; the ratio is taken to `orig` of the same
round, and the median and the quartiles are printed."""
import os, random, re, resource, statistics as st, subprocess, sys
from pathlib import Path
b, f = Path(sys.argv[1]), sys.argv[2]; rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 60
env = dict(os.environ, LC_ALL='C.UTF-8'); r = random.Random(1); null = open(os.devnull, 'w')
names = [l.split('\t')[:2] for l in (b/'list').read_text().splitlines()]
def cpu(cmd):
    a = resource.getrusage(resource.RUSAGE_CHILDREN); subprocess.run(['taskset', '-c', '1', *cmd], env=env, stdout=null, check=True)
    z = resource.getrusage(resource.RUSAGE_CHILDREN)
    return z.ru_utime + z.ru_stime - a.ru_utime - a.ru_stime
size = len(open(f, encoding='utf-8').read())
for prog, args in (('wc', ['-Lmw']), ('fold', ['-w20'])):
    vs = [n for p, n in names if p == prog]; t = {v: [] for v in vs}; ins = {}
    for v in vs:
        e = subprocess.run(['valgrind', '--tool=callgrind', '--callgrind-out-file=/dev/null', b/f'{prog}.{v}', *args, f], env=env, stdout=null, stderr=subprocess.PIPE, text=True).stderr
        ins[v] = int(re.search(r'Collected : (\d+)', e)[1])
    for _ in range(rounds):
        r.shuffle(vs)
        for v in vs: t[v].append(cpu([str(b/f'{prog}.{v}'), *args, *[f] * 5]))
    print(f'\n{prog} {" ".join(args)} {f} {b}: {size} characters, orig {st.median(t["orig"])*1000:.0f} ms, {ins["orig"]/size:.1f} instructions a character')
    print(f'{"version":28}{"time":>6}  {"quartiles":13}{"instr/char over orig":>22}')
    for p, v in names:
        if p != prog: continue
        q = st.quantiles([x / y for x, y in zip(t[v], t['orig'])], n=4)
        print(f'{v:28}{q[1]:6.2f}  [{q[0]:.2f}, {q[2]:.2f}]{(ins[v]-ins["orig"])/size:18.2f}')
