#!/usr/bin/env python3
"""--check の時間を1本ずつ測る。使い方: timing.py MAIN_COMPILER CANDIDATE_COMPILER OUT.tsv"""
import collections, glob, os, statistics as st, subprocess, sys, time
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = {'main': sys.argv[1], 'candidate': sys.argv[2]}
files = sorted(os.path.relpath(f, O) for p in ('groups', 'bad', 'combo', 'normal', 'results/empty_main') for f in glob.glob(f'{O}/{p}/*.nl'))
T = collections.defaultdict(list); rcs = {}
for rep in range(9):
    for f in files:
        for v in (('main', 'candidate') if rep % 2 else ('candidate', 'main')):
            t = time.perf_counter(); rc = subprocess.run([C[v], '--check', os.path.join(O, f)], capture_output=True).returncode
            T[v, f].append((time.perf_counter() - t) * 1000); assert rcs.setdefault((v, f), rc) == rc
with open(sys.argv[3], 'w') as o:
    o.write('file\tmain\tmain_median_ms\tmain_max_ms\tcandidate\tcandidate_median_ms\tcandidate_max_ms\n')
    for f in files:
        o.write(f + ''.join('\t%s\t%.2f\t%.2f' % ('accept' if rcs[v, f] == 0 else 'reject', st.median(T[v, f]), max(T[v, f])) for v in C) + '\n')
for v in C:
    for lab, ok in (('accept', True), ('reject', False)):
        xs = [st.median(T[v, f]) for f in files if (rcs[v, f] == 0) == ok]
        print('| %s | %s | %d | %.2f | %.2f |' % (v, lab, len(xs), st.median(xs), max(xs)))
