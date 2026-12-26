#!/usr/bin/env python3
"""原本を一度に測る。使い方: measure.py COMPILER OUTDIR [--gcc GCC] [--clang CLANG] [--reps N]"""
import argparse, json, os, re, statistics, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = {}
exec(open(os.path.join(ROOT, 'expect_good.py'), encoding='utf-8').read(), E)
BAD = json.load(open(os.path.join(ROOT, 'expect_bad.json'), encoding='utf-8'))
WRAP = '-Wl,' + ','.join('--wrap=' + f for f in ('malloc', 'calloc', 'realloc', 'aligned_alloc', 'posix_memalign', 'free'))
HOOK = r'''
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int armed, tries, got, freed;
static int refuse(void) {
    char key[24]; const char *f = getenv("FAIL");
    if (!armed) return 0;
    tries++;
    if (!f) return 0;
    snprintf(key, sizeof key, ",%d,", tries);
    return strstr(f, key) != NULL;
}
static void *seen(void *p) { if (armed && p) got++; return p; }
void *__real_malloc(size_t); void *__real_calloc(size_t, size_t); void *__real_realloc(void *, size_t);
void *__real_aligned_alloc(size_t, size_t); int __real_posix_memalign(void **, size_t, size_t); void __real_free(void *);
void *__wrap_malloc(size_t n) { return refuse() ? NULL : seen(__real_malloc(n)); }
void *__wrap_calloc(size_t a, size_t b) { return refuse() ? NULL : seen(__real_calloc(a, b)); }
void *__wrap_realloc(void *p, size_t n) { return refuse() ? NULL : seen(__real_realloc(p, n)); }
void *__wrap_aligned_alloc(size_t a, size_t n) { return refuse() ? NULL : seen(__real_aligned_alloc(a, n)); }
int __wrap_posix_memalign(void **p, size_t a, size_t n) { int r; if (refuse()) return ENOMEM; r = __real_posix_memalign(p, a, n); if (!r) seen(*p); return r; }
void __wrap_free(void *p) { if (armed && p) freed++; __real_free(p); }
'''
LIBMAIN = r'''
#include <stdint.h>
int main(int argc, char **argv) {
    size_t n = (size_t)(argc - 2), i, r;
    uint8_t *s = __real_malloc(n ? n : 1);
    for (i = 0; i < n; i++) s[i] = (uint8_t)atoi(argv[i + 2]);
    armed = 1;
    r = ENTRY(s, n, (uint8_t)atoi(argv[1]));
    armed = 0;
    __real_free(s);
    printf("%zu %d %d\n", r, got, freed);
    return 0;
}
'''
EXEHOOK = r'''
__attribute__((constructor)) static void begin(void) { armed = 1; }
__attribute__((destructor)) static void end(void) { armed = 0; printf("%d %d\n", got, freed); }
'''
def sh(cmd, **kw):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=120, **kw)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return 'timeout', '', ''
def check(cc, path, reps):
    ts = []
    for _ in range(reps):
        t = time.perf_counter(); r = sh([cc, '--check', path]); ts.append(time.perf_counter() - t)
    m = re.search(r':(\d+):(\d+)-(\d+):(\d+): error(?:\((\w+)\))?(?:\[([\w-]+)\])?', r[2] + r[1])
    d = {'rc': r[0], 'ms': round(statistics.median(ts) * 1000, 3), 'max_ms': round(max(ts) * 1000, 3), 'message': (r[2] + r[1])[:600]}
    if m: d.update(line=int(m[1]), end_line=int(m[3]), kind=m[5], code=m[6])
    return d
def good(a, name, rel, calls, is_main):
    src = os.path.join(ROOT, rel); res = {'id': name, 'file': rel, 'check': check(a.compiler, src, a.reps)}
    if res['check']['rc'] != 0: return res
    d = os.path.join(a.out, name); os.makedirs(d, exist_ok=True)
    cfile = os.path.join(ROOT, 'combo', 'c', name + '.c'); foreign = os.path.exists(cfile); files = []
    if is_main:
        r = sh([a.compiler, '--emit-c17-to', d + '/unit.c', src]); files = [d + '/unit.c']
        open(d + '/drive.c', 'w').write(HOOK + EXEHOOK)
    else:
        cmd = [a.compiler, '--emit-c-library', d + '/unit', src]
        if 'extern(c)' in open(src).read() or 'extern(c,' in open(src).read(): cmd += ['--c-header', ROOT + '/combo/c/handle.h']
        r = sh(cmd); files = [d + '/unit.c'] + ([d + '/unit_extern.c'] if os.path.exists(d + '/unit_extern.c') else [])
        entry = 'drive' if foreign else 'run'
        proto = 'size_t drive(const uint8_t *, size_t, uint8_t);\n' if foreign else '#include "unit.h"\n'
        open(d + '/drive.c', 'w').write(HOOK + '#include <stdint.h>\n' + proto + LIBMAIN.replace('ENTRY', entry))
        if foreign: files += [cfile, ROOT + '/combo/c/handle.c']
    res['emit'] = {'rc': r[0], 'message': (r[2] + r[1])[:600]}
    if r[0] != 0: return res
    res['builds'] = {}
    for cname, cc in (('gcc', a.gcc), ('clang', a.clang)):
        for mode, flags in (('san', ['-O1', '-g', '-fsanitize=address,undefined', '-fno-sanitize-recover=all']), ('o3', ['-O3'])):
            exe = f'{d}/{cname}_{mode}'
            r = sh([cc, '-std=c17', *flags, '-I', d, '-I', ROOT + '/combo/c', *files, d + '/drive.c', WRAP, '-o', exe])
            b = {'compile_rc': r[0], 'message': r[2][:600]}; res['builds'][f'{cname}_{mode}'] = b
            if r[0] != 0: continue
            b['calls'] = []
            for c in calls:
                n = 2 if is_main else 5
                fail = c[n] if len(c) > n else []
                env = dict(os.environ, FAIL=',' + ','.join(map(str, fail)) + ',')
                q = sh([exe] + ([] if is_main else [str(c[1])] + [str(v) for v in c[0]]), env=env)
                want = f'{c[0]} {c[1]}' if is_main else f'{c[2]} {c[3]} {c[4]}'
                b['calls'].append({'ok': q[0] == 0 and q[1].strip() == want, 'want': want, 'got': q[1].strip(), 'rc': q[0], 'err': q[2][:400]})
    return res
def bad(a, b):
    src = open(os.path.join(ROOT, b['file'])).read(); i = src.index('fn main() -> unit {')
    p = f"{a.out}/{b['id']}_empty_main.nl"; open(p, 'w').write(src[:i] + 'fn main() -> unit { unit }\n')
    out = dict(b)
    for k, f in (('full', os.path.join(ROOT, b['file'])), ('empty_main', p)):
        r = check(a.compiler, f, a.reps)
        r['verdict'] = 'FALSE_ACCEPT' if r['rc'] == 0 else 'no_evidence' if 'line' not in r else 'same_line' if r['line'] == b['line'] else 'elsewhere'
        out[k] = r
    return out
def main():
    p = argparse.ArgumentParser(); p.add_argument('compiler'); p.add_argument('out')
    p.add_argument('--gcc', default='gcc-14'); p.add_argument('--clang', default='clang'); p.add_argument('--reps', type=int, default=5)
    a = p.parse_args(); os.makedirs(a.out, exist_ok=True)
    jobs = [(f'{g}_{v}', f'groups/{g}_{v}.nl', c, False) for g, c in E['GROUPS'].items() for v in ('return', 'break', 'flag')]
    jobs += [(k, f'combo/{k}.nl', c, False) for k, c in E['COMBO'].items()] + [(k, f'combo/{k}.nl', c, True) for k, c in E['MAIN'].items()]
    jobs += [(k, f'normal/{k}.nl', c, False) for k, c in E['NORMAL'].items()]
    with ThreadPoolExecutor(4) as ex:
        g = list(ex.map(lambda j: good(a, *j), jobs)); b = list(ex.map(lambda x: bad(a, x), BAD))
    json.dump({'good': g, 'bad': b}, open(a.out + '/result.json', 'w'), ensure_ascii=False, indent=1)
    for r in g:
        if r['check']['rc'] != 0: print(r['id'], 'CHECK', r['check'].get('kind'), r['check'].get('code'), r['check'].get('line')); continue
        if r['emit']['rc'] != 0: print(r['id'], 'EMIT_FAILED', r['emit']['message'][:200]); continue
        bs = r['builds']; f = [f'{k}:compile' for k, x in bs.items() if x['compile_rc'] != 0] + [f"{k}:want({c['want']})got({c['got']})rc{c['rc']}" for k, x in bs.items() for c in x.get('calls', []) if not c['ok']]
        print(r['id'], 'ok' if not f else 'WRONG ' + ' '.join(f[:6]))
    for r in b: print(r['id'], r['category'], r['full']['verdict'], r['empty_main']['verdict'])
    for label, xs in (('accept', [r['check'] for r in g if r['check']['rc'] == 0]), ('reject', [r['check'] for r in g if r['check']['rc'] != 0] + [r[k] for r in b for k in ('full', 'empty_main') if r[k]['rc'] != 0])):
        if xs: print(label, len(xs), 'median_ms', statistics.median(x['ms'] for x in xs), 'max_ms', max(x['max_ms'] for x in xs))
if __name__ == '__main__': main()
