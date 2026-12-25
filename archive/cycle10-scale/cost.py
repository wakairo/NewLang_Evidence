#!/usr/bin/env python3
"""cost.py NEWLANGC [NEWLANGC ...]: the instructions that CHECK takes on fixed inputs (#2509, 4). Times vary by a factor of two on a shared machine; these do not.

Needs valgrind. Prints one row for each input and one column for each compiler, and the ratio to the first one. About 2 minutes for a compiler."""
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))
INPUTS = ('call-scalar-128', 'call-closed-128', 'held-values-128', 'call-span-overlap-0064', 'call-span-overlap-0128', 'call-ref-read-0128', 'element-write-span-0512')
C = sys.argv[1:]
with tempfile.TemporaryDirectory() as d:
    subprocess.run([sys.executable, H + '/../cycle9-scale/scale.py', '--write', d, '128'], check=True, capture_output=True)
    subprocess.run([sys.executable, H + '/scale10.py', '--write', d, '64,128,512'], check=True, capture_output=True)

    def count(x):
        q = subprocess.run(['valgrind', '--tool=callgrind', '--callgrind-out-file=/dev/null', x[0], '--check', f'{d}/{x[1]}.nl'], capture_output=True, text=True)
        return int(re.search(r'Collected\s*:\s*(\d+)', q.stderr)[1]), q.returncode == 0
    with ThreadPoolExecutor(os.cpu_count()) as e:
        R = dict(zip([(c, i) for i in INPUTS for c in C], e.map(count, [(c, i) for i in INPUTS for c in C])))
print('| input | ' + ' | '.join(C) + ' |\n| --- |' + ' ---: |' * len(C))
for i in INPUTS:
    print(f'| {i} | ' + ' | '.join(f'{R[c, i][0]:,}' + ('' if R[c, i][1] else ' (refused)') + (f' ({R[c, i][0] / R[C[0], i][0]:.2f})' if c != C[0] else '') for c in C) + ' |')
