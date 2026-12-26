#!/usr/bin/env python3
"""toc.py NEWLANGC OUT.tsv PATH [...]: does every program that CHECK accepts become C that GCC 14 and Clang compile (#2548, #2543)?

A PATH is a set (.jsonl with `source`) or a directory with .nl files. EVERY=4 takes a quarter, always the same one (by the hash of the text).
Each program is tried as it stands, and in four forms where `main` becomes an ordinary function which an exported function calls, so the unit is a C library. The last three also add one opaque type of C:
  library   no opaque type; what differs from `plain` here has nothing to do with the type
  receive   the exported function gets a ref of the type and does nothing with it
  relay     it hands the ref on to another function of Pank, which does nothing with it
  declared  as receive, and a C function with such a parameter is declared and never called
CHECK must say of the last three what it says of `library`; a program without main gets an empty one. Units that already use extern(c) need their own header and are only counted.
Stages: `refused` CHECK refuses; `C refused CODE` CHECK accepts and no C is written; `gcc`/`clang` the C does not compile; `ok`."""
import collections
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from multiprocessing import Pool
EVERY = int(os.environ.get('EVERY', 1))
FORMS = {
    'library': 'export(c) fn ttt(l: u8) -> u8 {{\n {call}\n u8(1) }}\n',
    'receive': 'extern(c) type Ttt;\nexport(c) fn ttt(nonnull l: ref<write,Ttt>) -> u8 {{\n {call}\n u8(1) }}\n',
    'relay': 'extern(c) type Ttt;\nfn tttpass(l: ref<read,Ttt>) -> u8 {{ u8(1) }}\nexport(c) fn ttt(nonnull l: ref<write,Ttt>) -> u8 {{\n {call}\n tttpass(l) }}\n',
    'declared': 'extern(c) type Ttt;\nunchecked extern(c) fn tttuse(l: ref<write,Ttt>) -> u8;\nexport(c) fn ttt(nonnull l: ref<read,Ttt>) -> u8 {{\n {call}\n u8(1) }}\n'}
HEADER = '#include <stdint.h>\ntypedef struct Ttt { int n; } Ttt;\nuint8_t tttuse(Ttt *l);\n'
CC = ('gcc-14', 'clang')


def code(q):
    m = re.search(rb'\[([A-Z0-9-]+)\]', q.stderr)
    return m[1].decode() if m else f'exit {q.returncode}'


def compile_(d, files):
    for cc in CC:
        for f in files:
            q = subprocess.run([cc, '-std=c17', '-w', '-I' + d, '-c', f, '-o', '/dev/null'], capture_output=True, text=True)
            if q.returncode: return cc.split('-')[0] + ' ' + re.sub(r"\d+", 'N', (re.search(r'error: (.*)', q.stderr) or ['', q.stderr[:80]])[1])[:90]
    return 'ok'


def one(z):
    name, s = z
    if 'extern(c' in s: return name, {'plain': 'own header'}
    m = re.search(r'\bfn main\(\)\s*->\s*(\w+)', s)
    if not m and not re.search(r'\bfn main\(', s): s += '\nfn main() -> unit { unit }\n'; m = re.search(r'\bfn main\(\)\s*->\s*(\w+)', s)
    R = {}
    with tempfile.TemporaryDirectory() as d:
        open(d + '/ttt.h', 'w').write(HEADER)
        n = d + '/a.nl'
        open(n, 'w').write(s)
        q = subprocess.run([sys.argv[1], '--check', n], capture_output=True)
        if q.returncode: return name, {'plain': 'refused'}
        q = subprocess.run([sys.argv[1], n], capture_output=True)
        open(d + '/a.c', 'wb').write(q.stdout)
        R['plain'] = 'C refused ' + code(q) if q.returncode else compile_(d, [d + '/a.c'])
        if m:
            t = re.sub(r'\bmain\(', 'tttmain(', s) + '\n'
            for f, x in FORMS.items():
                open(n, 'w').write(t + x.format(call='tttmain();' if m[1] == 'unit' else 'let tttq = tttmain();'))
                q = subprocess.run([sys.argv[1], '--check', n], capture_output=True)
                if q.returncode: R[f] = 'refused ' + code(q); continue
                q = subprocess.run([sys.argv[1], '--emit-c-library', d + '/' + f, n, '--c-header', 'ttt.h'], capture_output=True)
                R[f] = 'C refused ' + code(q) if q.returncode else compile_(d, sorted(glob.glob(d + '/' + f + '*.c')))
    return name, R


def programs(paths):
    P = {}
    for f in paths:
        if os.path.isdir(f): L = [(os.path.relpath(x, f), open(x, errors='replace').read()) for x in sorted(glob.glob(f + '/**/*.nl', recursive=True))]
        else: L = [(('hidden ' if 'hidden' in f else os.path.basename(os.path.dirname(f)) + ' ') + str(z['id']), z['source']) for z in map(json.loads, open(f)) if 'source' in z and z.get('expected') != 'unsafe']
        for n, s in L:
            if int(hashlib.sha256(s.encode(errors='replace')).hexdigest(), 16) % EVERY == 0: P.setdefault(s, n)
    return [(n, s) for s, n in P.items()]


if __name__ == '__main__':
    T = collections.defaultdict(collections.Counter)
    with Pool(4) as p, open(sys.argv[2], 'w') as o:
        for n, R in p.imap(one, programs(sys.argv[3:]), 4):
            for f, r in R.items(): T[f][r] += 1; print(n, f, r, sep='\t', file=o, flush=True)
    F = ('plain', *FORMS)
    print('| CHECK accepts, then | ' + ' | '.join(F) + ' |\n| --- |' + ' ---: |' * len(F))
    for r in sorted({r for t in T.values() for r in t}, key=lambda r: (r != 'ok', r)): print(f'| {r} | ' + ' | '.join(str(T[f][r]) for f in F) + ' |')
