#!/usr/bin/env python3
"""Measure a compiler on the pairs of #2509 (HeapArray).

  measure6.py NEWLANGC heap-public.jsonl OUT.tsv   results and tables (Markdown on the standard output)
  measure6.py --unpack public.jsonl DIR          one .nl per input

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
m9.TARGET['loan-conflict'] = {'P3-REF-CONFLICT'}  # the code of the candidate e77ffc07; it was an empty set when the pairs were fixed
# A request just under PTRDIFF_MAX is legal and fails at run time. ASan ends the program there unless it is told to return null, as calloc does.
m9.TARGET['read-only'] |= {'SPAN-COPY-WRITE'}
m9.TARGET['length'] = {'SPAN-COPY-LENGTH'}  # copy_elements (#2517)
m9.TARGET['use-after-move'] = m9.TARGET['use-after-move'] | {'FIELD-STALE-BASE'}  # the same check, for t@data after t was moved
m9.ENV = {'ASAN_OPTIONS': 'allocator_may_return_null=1'}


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
    # The programs accept a failed allocation, so a type that always fails would pass. Run again without failures, with the exact values.
    m9.MASKS = [0]
    again = [z for z, r in zip(S, R) if z.get('strict') and r[:2] == ('NATIVE', 'ok')]
    with ThreadPoolExecutor(os.cpu_count()) as e:
        exact = list(e.map(lambda z: m9.measure(a[0], z['strict'], 'gcc-14'), again))
    crash += [z['id'] + ':exact' for z, r in zip(again, exact) if r[:2] != ('NATIVE', 'ok')]
    print(f"exact values, no failed allocation: {sum(r[:2] == ('NATIVE', 'ok') for r in exact)} of {len(again)} run\n")
    keys = (('column', lambda z: [z['column']]), ('place', lambda z: [z['column'] + ' ' + z['place']]), ('form', lambda z: [z['column'] + ' ' + z['form']]),
            ('carry', lambda z: [z['column'] + ' ' + z['carry']] if z['carry'] else []),
            ('axis', lambda z: [z['column'] + ' ' + x for x in z['axes'] if x.split(':')[0] in ('limit','mix','defect','fact','hazard','twin','spelling','origin')]))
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
