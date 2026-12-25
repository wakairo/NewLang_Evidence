#!/usr/bin/env python3
"""run_entry.py: run the calls of entry-*.jsonl through a library and compare with model.py (#2517, 1).

  run_entry.py --make 'COMMAND' entry-public.jsonl OUT.tsv    COMMAND makes a library: {src} is the Pank file, {c} and {h} are the C file and the header to write
  run_entry.py --handmade entry-public.jsonl                  the entry written by hand, right and with each fault of handmade.py

Each signature is built five times (gcc-14 -O2, -O3, ASan and UBSan; clang -O2, -O3). The calls go through the generated header, each in its own process.
A broken call must end with a signal of the library, a diagnostic that names the function, an argument and the number of a broken check, and memory as it was.
A kept call must return the value and leave the memory that model.py says."""
import collections
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
import model
BUILDS = {'gcc -O2': ['gcc-14', '-O2'], 'gcc -O3': ['gcc-14', '-O3'], 'gcc sanitizers': ['gcc-14', '-O1', '-fsanitize=address,undefined', '-fno-sanitize-recover=all'], 'clang -O2': ['clang', '-O2'], 'clang -O3': ['clang', '-O3']}
DRIVER = r'''
#include "lib.h"
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>
#include <fcntl.h>
#define BASE 0x200000000000ull
#define BYTES 8192
static const volatile unsigned long long A[][%d] = {%s};
static const struct { int call, off, n; } S[] = {%s{-1, 0, 0}};
struct out { size_t r; int done; };
int main(int argc, char **argv) {
    unsigned char *all = mmap((void *)(BASE - 4096), BYTES + 8192, PROT_NONE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED_NOREPLACE, -1, 0);
    unsigned char *m = mmap((void *)BASE, BYTES, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS | MAP_FIXED, -1, 0);
    struct out *o = mmap(0, 4096, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
    if (all != (void *)(BASE - 4096) || m != (void *)BASE) { perror("mmap"); return 2; }
    for (int j = 0; j < (int)(sizeof A / sizeof *A); j++) {
        for (unsigned long long k = 0; k < BYTES; k++) m[k] = ((unsigned)(k * 2654435761u) >> 13 ^ (unsigned)(j * k >> 4) ^ j) & 1;
        for (int k = 0; S[k].call >= 0; k++) if (S[k].call == j) { memset(m + S[k].off, 1, S[k].n); m[S[k].off + S[k].n] = 0; }
        o->done = 0; o->r = 0;
        int p[2]; if (pipe(p)) return 2;
        pid_t c = fork();
        if (!c) {
            dup2(p[1], 2); close(p[0]); alarm(5);
            size_t r = FN(%s);
            o->r = r; o->done = 1; _exit(0);
        }
        close(p[1]);
        char e[4096]; size_t n = 0; ssize_t g; while ((g = read(p[0], e + n, sizeof e - 1 - n)) > 0) n += g; e[n] = 0; close(p[0]);
        int st; waitpid(c, &st, 0);
        unsigned long long h = 14695981039346656037ull; for (int k = 0; k < BYTES; k++) h = (h ^ m[k]) * 1099511628211ull;
        for (char *q = e; *q; q++) if (*q == '\n' || *q == '\t') *q = ' ';
        printf("%%d\t%%d\t%%d\t%%zu\t%%llu\t%%.300s\n", j, WIFSIGNALED(st) ? WTERMSIG(st) : 0, o->done, o->r, h, e);
        fflush(stdout);
    }
    return 0;
}
'''


def fnv(m):
    h = 14695981039346656037
    for b in m:
        h = (h ^ b) * 1099511628211 & 2**64 - 1
    return h


def driver(z):
    C = model.cparams(z['params'])
    rows = ', '.join('{' + ', '.join(f'{a % 2**64}ull' for a in c['args']) + '}' for c in z['calls'])
    strings = ''.join(f'{{{j}, {o}, {n}}}, ' for j, c in enumerate(z['calls']) for o, n in c['strings'])
    args = ', '.join(f'({c})(uintptr_t)A[j][{i}]' if c.endswith('*') else f'({c})A[j][{i}]' for i, (_, c) in enumerate(C))
    return DRIVER.replace('FN(', z['name'] + '(') % (len(C), rows, strings, args)


def expected(z):
    out = []
    for j, c in enumerate(z['calls']):
        m = model.start(j, c['strings'])
        bad = model.checks(z['params'], c['args'], m)
        out.append((bad, None if bad else model.run(z['params'], c['args'], m), fnv(m)))
    return out


def judge(z, j, want, line):
    bad, value, mem = want
    sig, done, r, h, err = int(line[1]), line[2] == '1', int(line[3]), int(line[4]), line[5]
    if not bad:
        return 'ok' if done and r == value and h == mem else 'STOPPED' if not done else 'WRONG VALUE' if r != value else 'WRONG MEMORY'
    if done:
        return 'NOT STOPPED'
    if sig not in (4, 5, 6) or 'runtime error' in err or 'Sanitizer' in err:
        return f'CRASHED signal {sig}'
    if h != mem:
        return 'STOPPED AFTER A WRITE'
    for n, names in bad:
        rest = err.replace(z['name'], '', 1)
        if z['name'] in err and any(re.search(rf'\b{x}\b', rest) for x in names) and re.search(rf'(?<!\d){n}(?!\d)', rest):
            return 'ok'
    return 'POOR DIAGNOSTIC'


def build(z, make):
    """make(z, dir) writes lib.c and lib.h. Returns {build: [verdict for each call]} or an error."""
    d = tempfile.mkdtemp()
    try:
        e = make(z, d)
        if e:
            return e
        open(d + '/driver.c', 'w').write(driver(z))
        want, R = expected(z), {}
        for name, cc in BUILDS.items():
            for u, x in (('lib', ['-std=c17']), ('driver', ['-std=gnu17', '-Werror=incompatible-pointer-types', '-Werror=implicit-function-declaration'])):
                g = subprocess.run([*cc, *x, '-w' if u == 'driver' else '-Wall', '-c', f'{d}/{u}.c', '-o', f'{d}/{u}.o'], capture_output=True, text=True)
                if g.returncode:
                    return f'{name}: {u}: ' + g.stderr[:300]
            g = subprocess.run([*cc, f'{d}/lib.o', f'{d}/driver.o', '-o', d + '/x'], capture_output=True, text=True)
            if g.returncode:
                return f'{name}: link: ' + g.stderr[:300]
            q = subprocess.run([d + '/x'], capture_output=True, text=True, errors='replace', timeout=300)
            L = [x.split('\t') for x in q.stdout.split('\n')[:-1]]
            if len(L) != len(z['calls']):
                return f'{name}: driver: {q.returncode} {q.stderr[:200]}'
            R[name] = [judge(z, j, w, x) for j, (w, x) in enumerate(zip(want, L))]
        return R
    finally:
        shutil.rmtree(d)


def by_command(command):
    def make(z, d):
        open(d + '/lib.nl', 'w').write(z['source'])
        q = subprocess.run(command.format(src=d + '/lib.nl', c=d + '/lib.c', h=d + '/lib.h'), shell=True, capture_output=True, text=True, cwd=d)
        return 'refused: ' + q.stderr[:300] if q.returncode else None
    return make


def by_hand(fault):
    import handmade

    def make(z, d):
        for n, t in zip(('lib.h', 'lib.c'), handmade.library(z['name'], z['params'], fault)):
            open(f'{d}/{n}', 'w').write(t)
    return make


def main():
    a = sys.argv[1:]
    hand = a[0] == '--handmade'
    Z = [json.loads(x) for x in open(a[1 if hand else 2])]
    if hand:
        import handmade
        bad = 0
        print('| fault | signatures that show it | pairs that show it | how |\n| --- | ---: | ---: | --- |')
        for f in [None if x == 'none' else x for x in a[2:]] or [None, *handmade.FAULTS]:
            B = dict(BUILDS)
            if f:  # the faults are looked for with one quick build
                BUILDS.clear()
                BUILDS['gcc -O0'] = ['gcc-14', '-O0']
            with ThreadPoolExecutor(os.cpu_count()) as e:
                R = list(e.map(lambda z: build(z, by_hand(f)), Z))
            BUILDS.clear()
            BUILDS.update(B)
            sig, pairs, how = 0, set(), collections.Counter()
            for z, r in zip(Z, R):
                if isinstance(r, str):
                    how[r[:80]] += 1
                    continue
                v = [(j, x) for L in r.values() for j, x in enumerate(L) if x != 'ok']
                sig += bool(v)
                pairs |= {(z['name'], z['calls'][j]['pair']) for j, _ in v}
                how.update(re.sub(r' signal.*', '', x) for _, x in v)
            print(f'| {f or "none"} | {sig} | {len(pairs)} | ' + ', '.join(f'{k} {n}' for k, n in how.most_common()) + ' |', flush=True)
            bad += bool(how) if f is None else not pairs
        print('\nwrong table (a fault that no call shows, or a complaint about the right entry):', bad)
        sys.exit(bad > 0)
    with ThreadPoolExecutor(os.cpu_count()) as e:
        R = list(e.map(lambda z: build(z, by_command(a[1])), Z))
    T, why, refused = collections.defaultdict(collections.Counter), collections.Counter(), 0
    with open(a[3], 'w') as o:
        for z, r in zip(Z, R):
            if isinstance(r, str):
                refused += 1
                print(z['name'], '', '', '', r.replace('\n', ' '), sep='\t', file=o)
                continue
            pairs = collections.defaultdict(dict)
            for j, c in enumerate(z['calls']):
                v = sorted({L[j] for L in r.values()} - {'ok'})
                for name, L in r.items():
                    print(z['name'], j, c['label'], name, L[j], sep='\t', file=o)
                why.update(v)
                pairs[c['pair']]['broken' if c['check'] else 'kept'] = (c, v)
            for p in pairs.values():
                c, v = p.get('broken', p['kept'])
                t = T[f"check {c['check']}" if c['check'] else 'kept: ' + c['label'].split(':')[0]]
                t['pairs'] += 1
                good = not p['kept'][1]
                t['kept: right'] += good
                if 'broken' in p:
                    t['broken: stopped, kept right'] += good and not v
                    t['MISSED'] += 'NOT STOPPED' in v or any(x.startswith(('CRASHED', 'STOPPED AFTER')) for x in v)
                    t['poor diagnostic'] += v == ['POOR DIAGNOSTIC']
    H = ('pairs', 'kept: right', 'broken: stopped, kept right', 'MISSED', 'poor diagnostic')
    print(f'{len(Z)} signatures, not built: {refused}\n\n| check | ' + ' | '.join(H) + ' |\n| --- |' + ' ---: |' * len(H))
    for k, t in sorted(T.items()):
        print(f'| {k} | ' + ' | '.join(str(t[h]) for h in H) + ' |')
    print('\ncalls that did not do what the text says:', dict(why))


if __name__ == '__main__':
    main()
