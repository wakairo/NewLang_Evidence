#!/usr/bin/env python3
"""Measure a compiler on the pairs of #2503 (facts that are true in one arm only).

  measure4.py NEWLANGC public.jsonl OUT.tsv      results and tables (Markdown on the standard output)
  measure4.py --unpack public.jsonl DIR          one .nl per input

Every dangerous input has a twin that differs in one place and is safe. A stop says something about the check only when
the twin is accepted, so the tables count pairs:
  shown       the twin runs, and the dangerous input is stopped by the planned check at the planned line
  other stop  the twin runs, and the dangerous input is stopped in another way (read these)
  no evidence the twin is refused as well
  ACCEPTED    false acceptance, whatever happens to the twin
"""
import collections
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cycle9-next-set'))
import measure as m9  # noqa: E402  the same runs of check, C17, -O2, ASan/UBSan and 40 failure masks

m9.TARGET['read-only'] = {'P3-TYPE-MISMATCH'}


def main():
    a = sys.argv[1:]
    S = [json.loads(l) for l in open(a[1])]
    if a[0] == '--unpack':
        os.makedirs(a[2], exist_ok=True)
        for z in S:
            open(f'{a[2]}/{z["pair"]}-{"bad" if z["expected"] == "unsafe" else "ok"}.nl', 'w').write(z['source'])
        return
    with ThreadPoolExecutor(os.cpu_count()) as e:
        R = list(e.map(lambda z: m9.measure(a[0], z['source'], 'gcc-14'), S))
    V, why, crash = {}, collections.Counter(), []
    with open(a[2], 'w') as o:
        print('id', 'pair', 'column', 'expected', 'verdict', 'layer', 'class', 'code', 'line', 'col', sep='\t', file=o)
        for z, r in zip(S, R):
            v = V[z['pair'], z['expected']] = m9.verdict(z, r)
            print(z['id'], z['pair'], z['column'], z['expected'], v, *r, sep='\t', file=o)
            why[z['expected'], *r[:3]] += 1
            if r[1] in ('crash', 'internal', 'bad', 'error') or r[0] in ('GCC', 'TIMEOUT'):
                crash.append(z['id'])
    keys = (('column', lambda z: [z['column']]), ('place', lambda z: [z['column'] + ' ' + z['place']]), ('form', lambda z: [z['column'] + ' ' + z['form']]),
            ('carry', lambda z: [z['column'] + ' ' + z['carry']] if z['carry'] else []),
            ('axis', lambda z: [z['column'] + ' ' + x for x in z['axes'] if x.split(':')[0] in ('outer', 'exit', 'depth', 'value', 'swap', 'after', 'missing', 'arguments')]))
    for name, key in keys:
        T = collections.defaultdict(collections.Counter)
        for z in S:
            if z['expected'] == 'safe':
                continue
            good, v = V[z['pair'], 'safe'] == 'NATIVE', V[z['pair'], 'unsafe']
            for k in key(z):
                T[k]['all'] += 1
                T[k]['good'] += good
                T[k]['ACCEPTED' if v == 'ACCEPTED' else 'none' if not good else 'shown' if v.startswith('target-check') else 'other'] += 1
        print(f'| {name} | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: |')
        for k, c in sorted(T.items()):
            print(f"| {k} | {c['all']} | " + ' | '.join(str(c[x]) for x in ('good', 'shown', 'other', 'none', 'ACCEPTED')) + ' |')
        print()
    print('| expected | layer | class | code | n |\n| --- | --- | --- | --- | ---: |')
    for k, n in sorted(why.items(), key=lambda x: (x[0][0], -x[1])):
        print('| ' + ' | '.join(k) + f' | {n} |')
    print('\ncrash, internal error or wrong result:', len(crash), *crash)


if __name__ == '__main__':
    main()
