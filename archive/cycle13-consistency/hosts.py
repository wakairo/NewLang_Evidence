#!/usr/bin/env python3
"""hosts.py NEWLANGC COMPILER_REPOSITORY HOSTS.jsonl [OUT.tsv]: does a function that has nothing to do with a program change its answer? (#2528, 1)

The programs are .nl files of the repository that a compiler accepted when the set was fixed and that judge5.py finds safe; the function is right, or its wrong twin.
right: accepted before and after the program, with and without export(c), when each of the two is accepted alone. wrong: refused."""
import collections
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
nl, repo, Z = sys.argv[1], sys.argv[2], [json.loads(x) for x in open(sys.argv[3])]
PLACE = {'alone': lambda t, z: t, 'the function alone': lambda t, z: z['plain'] + 'fn main() -> unit { unit }\n', 'after': lambda t, z: t + '\n' + z['plain'], 'before': lambda t, z: z['plain'] + t,
         'exported, after': lambda t, z: t + '\n' + z['exported'], 'exported, before': lambda t, z: z['exported'] + t}


def one(z):
    R, t = {}, open(os.path.join(repo, z['host'])).read()
    if hashlib.sha256(t.encode()).hexdigest() != z['host_sha256']:
        return None
    with tempfile.TemporaryDirectory() as d:
        for k, put in PLACE.items():
            if k in ('alone', 'the function alone') and z['twin'] != 'ok':
                continue
            with open(d + '/p.nl', 'w') as f:
                f.write(put(t, z))
            for m, o in (('check', ['--check']), ('c17', ['--emit-c17-to', d + '/p.c']), ('library', ['--emit-c-library', d + '/lib'])):
                if m == 'library' and 'export(c)' not in put(t, z):
                    continue
                q = subprocess.run([nl, *o, d + '/p.nl'], capture_output=True, text=True, timeout=120)
                c = re.search(r'\w+\)\[([^]]+)\]', q.stderr)
                R[k, m] = 'accepted' if not q.returncode else 'CRASH' if q.returncode < 0 or not c or 'nternal' in q.stderr else c[1]
    return R


with ThreadPoolExecutor(os.cpu_count()) as e:
    L = list(e.map(one, Z))
T, S, bad, split = collections.defaultdict(collections.Counter), collections.Counter(), [], set()
with open(sys.argv[4] if len(sys.argv) > 4 else os.devnull, 'w') as f:
    for z, r in zip(Z, L):
        for (k, m), x in (r or {}).items():
            base = r.get(('alone', m), 'accepted') if z['twin'] == 'ok' else None
            if z['twin'] != 'ok':
                v = 'WRONG' if x in ('accepted', 'CRASH') else 'refused'
            elif x == 'CRASH':
                v = 'WRONG'
            else:
                v = 'accepted' if x == 'accepted' else 'one alone is refused' if base != 'accepted' or r['the function alone', 'check'] != 'accepted' else 'split'
            if v == 'split':
                S[k, m, x] += 1
                split.add(z['host'])
            if v == 'WRONG':
                bad.append((z['host'], z['group'], z['twin'], k, m, x))
            T['right' if z['twin'] == 'ok' else 'wrong', k, m][v] += 1
            print(z['host'], z['group'], z['twin'], k, m, x, v, sep='\t', file=f)
H = ('accepted', 'split', 'one alone is refused', 'refused', 'WRONG')
print(len({z['host'] for z in Z}), 'programs;', sum(r is None for r in L), 'rows left out, the file has changed')
print('| added function | place | command | ' + ' | '.join(H) + ' |\n| --- | --- | --- |' + ' ---: |' * 5)
for k, c in sorted(T.items()):
    print('| ' + ' | '.join(k) + ' | ' + ' | '.join(str(c[x]) for x in H) + ' |')
print('\nprograms with a split:', len(split))
for k, n in S.most_common(20):
    print(n, *k, sep=' | ')
print('accepted and wrong, or crash:', len(bad), *(bad[:5] if 'hidden' not in sys.argv[3] else []))
sys.exit(bool(bad))
