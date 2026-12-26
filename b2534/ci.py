#!/usr/bin/env python3
"""Per-test seconds of two main runs, side by side.

usage: ci.py BEFORE_DIR AFTER_DIR   (each holds one `JOB NAME.log` per job, from `gh api .../actions/jobs/ID/logs`)"""
import pathlib, re, statistics, sys
def read(d):
    return {p.stem: {m[1]: float(m[2]) for m in re.finditer(r'Test\s+#\d+: (\S+) \.*\s*(?:Passed|\*+\w+)\s+([\d.]+) sec', p.read_text(errors='replace'))} for p in pathlib.Path(d).glob('*.log')}
b, a = map(read, sys.argv[1:3])
print('job | tests before | tests after | median ratio | rollback share | p2525 s')
for j in sorted(a.keys() & b.keys()):
    c = [k for k in a[j].keys() & b[j].keys() if b[j][k] >= 1]
    if len(c) < 50: continue
    t = sum(a[j].values())
    print(j, round(sum(b[j].values())), round(t), '%.2f' % statistics.median(a[j][k] / b[j][k] for k in c), '%.0f%%' % (100 * sum(x for k, x in a[j].items() if 'rollback' in k) / t), round(sum(x for k, x in a[j].items() if 'p2525' in k)), sep=' | ')
