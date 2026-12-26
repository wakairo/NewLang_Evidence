#!/usr/bin/env python3
"""consistency.py NEWLANGC SET.jsonl OUT.tsv [NAME]: one function, placed in 21 ways and given to three commands (#2528, 1).

The expected answer comes from judge7.py, not from another way: a compiler that is wrong in every way alike is still found wrong.
Commands may differ only as the README says. For the rest, one function must get one answer:
  WRONG      a wrong function, or a call that breaks the types, is accepted
  split      a right function that is accepted alone is refused in this way (the rule of the release)
  no proof   a right function that is refused alone as well
  C refuses  --check accepts, a command that writes C refuses
A wrong function that is refused counts as evidence only when its right twin is accepted in the same place:
  shown      it stops on a line where judge7.py finds an operation that goes wrong
  other stop it stops on another line
  no evidence the right twin is refused as well
An accepted program with a main is built with gcc-14 and run; its asserts hold the values that judge7.py found."""
import collections
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

CC = ['gcc-14', '-std=c17', '-O2', '-fsanitize=address,undefined', '-fno-sanitize-recover=all', '-w']


def commands(s):
    """what each command must be able to take (README, 'what may differ')"""
    return ['check'] + ['c17'] * ('fn main() -> unit' in s) + ['library'] * ('export(c)' in s)


def run(a):
    nl, z = a
    R = {}
    with tempfile.TemporaryDirectory() as d:
        with open(d + '/p.nl', 'w') as f:
            f.write(z['source'])
        for m in commands(z['source']):
            opt = {'check': ['--check'], 'c17': ['--emit-c17-to', d + '/p.c'], 'library': ['--emit-c-library', d + '/lib']}[m]
            q = subprocess.run([nl, *opt, d + '/p.nl'], capture_output=True, text=True, timeout=120)
            c = re.search(r':(\d+):(\d+)-\d+:\d+: error\((\w+)\)\[([^]]+)\]', q.stderr) or re.search(r'()()error\((\w+)\)\[([^]]+)\]', q.stderr)
            R[m] = 'accepted' if q.returncode == 0 else 'CRASH' if q.returncode < 0 or 'nternal' in q.stderr or not c else '%s %s %s:%s' % (c[4], c[3], c[1], c[2])
        if R.get('c17') == 'accepted' and z['expected'] == 'accepted':
            q = subprocess.run([*CC, d + '/p.c', '-o', d + '/p'], capture_output=True, text=True)
            R['native'] = 'CC' if q.returncode else 'ran' if subprocess.run([d + '/p'], capture_output=True, timeout=60).returncode == 0 else 'WRONG VALUE'
        if R.get('library') == 'accepted':
            q = subprocess.run(['gcc-14', '-std=c17', '-O1', '-w', '-c', d + '/lib.c', '-o', d + '/lib.o'], capture_output=True)
            R['object'] = 'CC' if q.returncode else 'built'
    return R


def main():
    nl, src, out = sys.argv[1:4]
    Z = [json.loads(x) for x in open(src)]
    with ThreadPoolExecutor(os.cpu_count()) as e:
        L = list(e.map(run, [(nl, z) for z in Z]))
    alone = {(z['group'], z['twin']): r['check'] for z, r in zip(Z, L) if z['variant'] == 'definition'}
    right = {(z['group'], z['variant'], m): x for z, r in zip(Z, L) if z['twin'] == 'ok' for m, x in r.items()}
    T, W, stop, S = collections.defaultdict(collections.Counter), [], collections.Counter(), collections.Counter()
    groups = collections.defaultdict(set)
    with open(out, 'w') as f:
        print('id', 'group', 'twin', 'variant', 'expected', 'command', 'result', 'verdict', sep='\t', file=f)
        for z, r in zip(Z, L):
            for m, x in r.items():
                if m in ('native', 'object'):
                    v = 'ok' if x in ('ran', 'built') else 'WRONG'
                elif x == 'CRASH':
                    v = 'WRONG'
                elif z['expected'] == 'refused':
                    twin = right.get((z['group'], z['variant'], m)) == 'accepted'
                    v = 'WRONG' if x == 'accepted' else 'ok' if z['twin'] == 'bad call' else 'no evidence' if not twin else 'shown' if int(x.split(' ')[2].split(':')[0] or 0) in z['lines'] else 'other stop'
                    stop[z['twin'] == 'bad call', x.split(' ')[0]] += 1
                elif x == 'accepted':
                    v = 'ok'
                else:
                    v = 'no proof' if alone[z['group'], z['twin']] != 'accepted' else 'C refuses' if m != 'check' and r['check'] == 'accepted' else 'split'
                    S[v, z['variant'], m, x.split(' ')[0]] += v != 'no proof'
                T[('right' if z['expected'] == 'accepted' else 'bad call' if z['twin'] == 'bad call' else 'wrong'), z['variant'] if z['twin'] != 'bad call' else 'bad call', m][v] += 1
                groups[v].add((z['group'], z['twin']))
                if v == 'WRONG':
                    W.append((z['id'], z['group'], z['twin'], z['variant'], m, x))
                print(z['id'], z['group'], z['twin'], z['variant'], z['expected'], m, x, v, sep='\t', file=f)
    good = [k for k in alone if k[1] == 'ok']
    print(f"{len(Z)} programs, {len(alone)} functions ({len(good)} right); right and accepted alone: {sum(alone[k] == 'accepted' for k in good)}")
    print('| function | placed | command | ok | split | C refuses | no proof | shown | other stop | no evidence | WRONG |\n| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |')
    for k, c in sorted(T.items()):
        print('| ' + ' | '.join(k) + ' | ' + ' | '.join(str(c[x]) for x in ('ok', 'split', 'C refuses', 'no proof', 'shown', 'other stop', 'no evidence', 'WRONG')) + ' |')
    print('\nright functions with a split:', len(groups['split']), *(sorted(g for g, _ in groups['split']) if 'hidden' not in src else []))
    print('right functions where only the C is refused:', len(groups['C refuses']))
    for k, n in S.most_common(30):
        if n:
            print(n, *k, sep=' | ')
    print('stops of wrong functions:', dict(collections.Counter({k[1]: n for k, n in stop.items() if not k[0]}).most_common()))
    print('stops of bad calls:', dict(collections.Counter({k[1]: n for k, n in stop.items() if k[0]}).most_common()))
    print('accepted and wrong, wrong value or crash:', len(W), *(W[:10] if 'hidden' not in src else []), sep='\n')
    sys.exit(bool(W))


if __name__ == '__main__':
    main()
