#!/usr/bin/env python3
"""Measure a compiler on the #2481 set. Expectations are read from the input file and are never derived from the compiler.

  measure.py NEWLANGC public.jsonl OUT.tsv [--gcc gcc-14]
  measure.py --unpack public.jsonl DIR        write one .nl per input

An accepted input is built twice (-O2, and -O1 with ASan and UBSan) and run with 30 allocation-failure masks.
Classes for dangerous inputs:
  target-check     the check for this kind of error, at the first wrong operation (for leak and join: at any position,
                   because the compiler reports the owner or the join, not the end of the scope)
  target-elsewhere the check for this kind of error, at another line
  at-operation     another diagnostic on the line of the first wrong operation, or of a call that leads to it: reason unknown
  elsewhere        another diagnostic at another line: says nothing about this error
  ACCEPTED         false acceptance
"""
import collections, json, os, random, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

TARGET = {
    'stale': {'P3-STALE-POINTER'},
    'domain': {'ALLOCATED-DOMAIN-MISMATCH', 'P3-DOMAIN-MISMATCH'},
    'leak': {'P5-SCOPE-OBLIGATION'},
    'join': {'P6-AVAILABILITY-JOIN'},
    'pair': {'P4-ALLOCATION-MISMATCH'},
    'live-root': {'P3-GOVERNED-ROOTS-LIVE'},
    'ref-escape': {'P8-EXIT-DEPENDENCY'},
    'use-after-move': {'P3-USE-AFTER-CONSUME', 'P3-DEAD-DOMAIN'},
}
# Bit i of FAILMASK makes the i-th allocation of the program fail.
FAIL = r'''#include <errno.h>
#include <stdlib.h>
static int n, on;
static unsigned long long m;
static int bad(void) {
  if (!on) { const char *e = getenv("FAILMASK"); m = e ? strtoull(e, 0, 10) : 0; on = 1; }
  int r = n < 64 && ((m >> n) & 1);
  ++n;
  return r;
}
void *__real_malloc(size_t);
void *__wrap_malloc(size_t s) { return bad() ? 0 : __real_malloc(s); }
void *__real_calloc(size_t, size_t);
void *__wrap_calloc(size_t a, size_t s) { return bad() ? 0 : __real_calloc(a, s); }
void *__real_aligned_alloc(size_t, size_t);
void *__wrap_aligned_alloc(size_t a, size_t s) { return bad() ? 0 : __real_aligned_alloc(a, s); }
int __real_posix_memalign(void **, size_t, size_t);
int __wrap_posix_memalign(void **p, size_t a, size_t s) { return bad() ? ENOMEM : __real_posix_memalign(p, a, s); }
'''
WRAP = ['-Wl,--wrap=' + f for f in ('malloc', 'calloc', 'aligned_alloc', 'posix_memalign')]
_r = random.Random(1)
MASKS = [0] + [1 << i for i in range(9)] + [_r.getrandbits(8) for _ in range(20)]


def diagnostic(q):
    m = re.search(r':(\d+):(\d+)-\d+:\d+: error\((\w+)\)\[([^\]]+)\]', q.stderr)
    if m:
        return m[3], m[4], int(m[1]), int(m[2])
    m = re.search(r'error\((\w+)\)\[([^\]]+)\]', q.stderr)
    return (m[1], m[2], 0, 0) if m else ('crash', f'exit{q.returncode}', 0, 0)


def measure(nlc, src, gcc):
    """-> layer reached, diagnostic class, code, line, column"""
    d = tempfile.mkdtemp()
    run = lambda c, **k: subprocess.run(c, capture_output=True, text=True, timeout=120, **k)
    try:
        f = d + '/p.nl'
        open(f, 'w').write(src)
        q = run([nlc, '--check', f])
        if q.returncode:
            return ('CHECK', *diagnostic(q))
        q = run([nlc, f])
        if q.returncode:
            return ('C17', *diagnostic(q))
        open(d + '/p.c', 'w').write(q.stdout)
        open(d + '/f.c', 'w').write(FAIL)
        for opt in (['-O2'], ['-O1', '-fsanitize=address,undefined', '-fno-sanitize-recover=all']):
            g = run([gcc, '-std=c17', *opt, d + '/p.c', d + '/f.c', *WRAP, '-o', d + '/x'])
            if g.returncode:
                return 'GCC', 'error', g.stderr.splitlines()[0][:80], 0, 0
            for m in MASKS:
                p = run([d + '/x'], env={'FAILMASK': str(m)})
                if p.returncode:
                    return 'NATIVE', 'bad', f'{opt[0]} mask={m} exit={p.returncode}', 0, 0
        return 'NATIVE', 'ok', '', 0, 0
    except subprocess.TimeoutExpired as x:
        return 'TIMEOUT', 'crash', os.path.basename(str(x.cmd[0])), 0, 0
    finally:
        shutil.rmtree(d)


def verdict(z, r):
    layer, cls, code, line, _ = r
    if z['expected'] == 'safe':
        return 'NATIVE' if (layer, cls) == ('NATIVE', 'ok') else f'stopped:{layer}'
    if layer != 'CHECK':
        return 'TIMEOUT' if layer == 'TIMEOUT' else 'ACCEPTED'
    at = line in {z['line'], *(c[0] for c in z['callers'])}
    if code in TARGET[z['kind']]:
        return 'target-check' if at or z['kind'] in ('leak', 'join') else 'target-elsewhere'
    return 'at-operation' if at else 'elsewhere'


def main():
    a = sys.argv[1:]
    if a[0] == '--unpack':
        os.makedirs(a[2], exist_ok=True)
        for l in open(a[1]):
            z = json.loads(l)
            open(f'{a[2]}/{z["id"]}.nl', 'w').write(z['source'])
        return
    gcc = a[a.index('--gcc') + 1] if '--gcc' in a else 'gcc-14'
    S = [json.loads(l) for l in open(a[1])]
    with ThreadPoolExecutor(os.cpu_count()) as e:
        R = list(e.map(lambda z: measure(a[0], z['source'], gcc), S))
    tot = collections.Counter()
    why = collections.Counter()
    with open(a[2], 'w') as o:
        print('id', 'column', 'expected', 'kind', 'verdict', 'layer', 'class', 'code', 'line', 'col', sep='\t', file=o)
        for z, r in zip(S, R):
            v = verdict(z, r)
            print(z['id'], z['column'], z['expected'], z['kind'], v, *r, sep='\t', file=o)
            tot[z['column'], z['expected'], v] += 1
            why[z['column'], z['expected'], r[0], r[1], r[2]] += 1
    for t in (tot, why):
        for k, n in sorted(t.items(), key=lambda x: (x[0][:2], -x[1])):
            print(n, *k, sep='\t')
        print()


if __name__ == '__main__':
    main()
