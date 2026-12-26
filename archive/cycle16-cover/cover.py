#!/usr/bin/env python3
"""cover.py BUILD BEFORE AFTER [LEAVE_OUT.c …]: what of the compiler did the old programs exercise that the new ones do not (#2476)?

BUILD is a build directory of the compiler with -O0 --coverage; for AFTER it runs with STOP=1, which a patched nl_checked_c_node may take as "refuse" (see README). BEFORE and AFTER are files with one path of a program per line. Every program goes through --check and through the writer of C.
Prints the lines of src/ that BEFORE runs and AFTER does not, by function, without the files named (those that are to be removed)."""
import collections
import glob
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
B = os.path.abspath(sys.argv[1])


def lines(paths, stop=False):
    for f in glob.glob(B + '/**/*.gcda', recursive=True): os.unlink(f)
    nl = B + '/newlangc'

    def one(p): return [subprocess.run([nl, *o, p], capture_output=True, env=dict(os.environ, **({"STOP": "1"} if stop else {}))).returncode for o in (['--check'], [])]
    with ThreadPoolExecutor(3) as ex: codes = collections.Counter(map(tuple, ex.map(one, paths)))
    hit = collections.defaultdict(dict)
    for g in glob.glob(B + '/**/src/*.gcda', recursive=True):
        q = subprocess.run(['gcov-14', '--json-format', '--stdout', g], capture_output=True, text=True, cwd=os.path.dirname(g))
        for doc in filter(None, q.stdout.split('\n')):
            for f in json.loads(doc)['files']:
                for l in f['lines']:
                    if l['count']: hit[os.path.basename(f['file'])][l['line_number']] = l.get('function_name', '')
    return hit, codes


def main():
    a, b = ([l.strip() for l in open(p) if l.strip()] for p in sys.argv[2:4])
    (x, cx), (y, cy) = lines(a), lines(b, True)
    print(f'before: {len(a)} programs, exit codes of CHECK and C {dict(cx)}\nafter: {len(b)} programs, {dict(cy)}\n')
    lost, tot = collections.Counter(), 0
    where = collections.defaultdict(list)
    for f, L in x.items():
        if f in sys.argv[4:]: continue
        tot += len(L)
        for n, fn in L.items():
            if n not in y.get(f, {}): lost[f, fn] += 1; where[f, fn].append(n)
    print(f'lines of src/ run before: {tot}, of these not run after: {sum(lost.values())}\n\n| file | function | lines | still run after | which |\n| --- | --- | ---: | ---: | --- |')
    left = collections.Counter((f, fn) for f, L in y.items() for fn in L.values())
    for (f, fn), n in lost.most_common(): print(f'| {f} | {fn} | {n} | {left[f, fn]} | {" ".join(map(str, sorted(where[f, fn])[:12]))}{" …" if n > 12 else ""} |')


main()
