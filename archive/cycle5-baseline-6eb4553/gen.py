"""Stage A baseline: same meaning, different number of allocations, Domains, free order and place. usage: gen.py NEWLANGC OUTDIR"""
import subprocess, sys, itertools, os
NL, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
S = 'struct Node { p: u8, q: u8 }\n'
RAW_FREE = 'let OneBacking { allocation, raw } = g%d; deallocate(allocation, raw);'

def raw(n, order, i=0, live=()):
    """n nested raw grants, freed in the given order"""
    free = lambda ks: ' '.join(f'deallocate(al{k}, rw{k});' for k in ks)
    if i == n:
        return free([k for k in order if k < n]) + ' unit'
    none = free(sorted(range(i), reverse=True)) + ' unit'
    return (f'match try_allocate_one<u8>() {{ None => {{ {none} }}, Some(g{i}) => {{ '
            f'let OneBacking {{ allocation, raw }} = g{i}; let al{i} = allocation; let rw{i} = raw; '
            f'{raw(n, order, i+1)} }}, }}')

def init(n, shared, order, i=0):
    """n nested initialized nodes, in one shared Domain or one Domain each"""
    d = (lambda k: 'life') if shared else (lambda k: f'life{k}')
    def clean(ks):
        s = ''
        for k in ks:
            s += (f'let e{k} = loan_exclusive_read({d(k)}) {{ |z| destroy(p{k}, z) }}; '
                  f'let f{k} = erase_slot<Node>(e{k}); deallocate(al{k}, f{k}); ')
            if not shared: s += f'finalize_domain(life{k}); '
        if shared and ks: s += 'finalize_domain(life); '
        return s
    if i == n:
        rd = ''.join(f'let x{k} = loan_read({d(k)}) {{ |s| let r = ref_from_ptr(read, p{k}, s); read(r@p) }}; assert(x{k} == u8({k+1})); ' for k in range(n))
        return rd + clean([k for k in order if k < n]) + 'unit'
    dom = 'let life = lifetime_domain(); ' if shared and i == 0 else '' if shared else f'let life{i} = lifetime_domain(); '
    return (f'match try_allocate_one<Node>() {{ None => {{ {clean(sorted(range(i), reverse=True))}unit }}, Some(g{i}) => {{ {dom}'
            f'let OneBacking {{ allocation, raw }} = g{i}; let al{i} = allocation; let v{i} = into_slot<Node>(raw); '
            f'let p{i} = loan_read({d(i)}) {{ |s| initialize(v{i}, Node {{ p: u8({i+1}), q: u8(2) }}, s) }}; '
            f'{init(n, shared, order, i+1)} }}, }}')

def loop(n, body, pre=''):
    return f'loop (i = usize(0)) {{ if (i < usize({n})) {{ {body}; continue(i + usize(1)); }} else {{ break unit; }} }}'
main = lambda b: 'fn main() -> unit { ' + b + ' }\n'
cases = {}
for n in range(1, 7):
    lifo, fifo = list(range(n))[::-1], list(range(n))
    cases[f'raw-n{n}-lifo'] = main(raw(n, lifo))
    if n > 1: cases[f'raw-n{n}-fifo'] = main(raw(n, fifo))
    for sh in (True, False):
        t = 'shared' if sh else 'separate'
        cases[f'node-n{n}-{t}-lifo'] = S + main(init(n, sh, lifo))
        if n > 1: cases[f'node-n{n}-{t}-fifo'] = S + main(init(n, sh, fifo))
for n in (2, 3, 6):
    cases[f'seq-n{n}'] = main('; '.join([raw(1, [0])]*n))
    cases[f'seqnode-n{n}'] = S + main('; '.join([init(1, True, [0])]*n))
H = 'fn h() -> unit { %s }\n'
for name, b, pre in (('raw', raw(1, [0]), ''), ('node', init(1, True, [0]), S), ('raw2', raw(2, [1, 0]), ''), ('node2', init(2, True, [1, 0]), S)):
    for n in (0, 1, 3):
        cases[f'loop-{name}-direct-{n}'] = pre + main(loop(n, b))
        cases[f'loop-{name}-helper-{n}'] = pre + H % b + main(loop(n, 'h()'))
cases['live-outside-loop-direct'] = main(raw(1, [0]).replace('deallocate(al0, rw0); unit', loop(3, raw(1, [0]).replace('g0', 'h0').replace('al0', 'bl0').replace('rw0', 'sw0')) + '; deallocate(al0, rw0); unit'))
cases['live-outside-loop-helper'] = H % raw(1, [0]) + main(raw(1, [0]).replace('deallocate(al0, rw0); unit', loop(3, 'h()') + '; deallocate(al0, rw0); unit'))
WRAP = OUT + '/wrap.c'
open(WRAP, 'w').write('''#include <stdlib.h>
#include <stdio.h>
void *__real_malloc(size_t);void __real_free(void*);static long n,a,f;static void*p[64];
static void rep(void){fprintf(stderr,"req=%ld alloc=%ld free=%ld\\n",n,a,f);}
void *__wrap_malloc(size_t s){static int i;if(!i){i=1;atexit(rep);}n++;char*k=getenv("FAILN"),*m=getenv("FAILM");if(k&&(m?n>=atol(k):n==atol(k)))return 0;void*r=__real_malloc(s);p[a++]=r;return r;}
void __wrap_free(void*q){if(!q)return;for(int i=0;i<64;i++)if(p[i]==q){p[i]=0;f++;__real_free(q);return;}fprintf(stderr,"BADFREE\\n");abort();}
''')
def run(name, t):
    p = f'{OUT}/{name}.nl'; open(p, 'w').write(t)
    q = subprocess.run([NL, '--check', p], capture_output=True, text=True)
    if q.returncode: return 'CHECK ' + (q.stderr.split('[')[1].split(']')[0] if '[' in q.stderr else q.stderr[:90])
    q = subprocess.run([NL, p], capture_output=True, text=True)
    if q.returncode: return 'C17 ' + q.stderr.strip()[:90]
    open(p[:-3]+'.c', 'w').write(q.stdout)
    for o in ('-O0', '-O2'):
        c = subprocess.run(['gcc-14', '-std=c17', '-Wall', '-Wextra', '-Wpedantic', '-Werror', o, '-Wl,--wrap=malloc,--wrap=free', p[:-3]+'.c', WRAP, '-o', p[:-3]], capture_output=True, text=True)
        if c.returncode: return 'CC ' + c.stderr[:200]
        k = 0; paths = 0
        while True:
            for m in ([None] if k == 0 else [None, '1']):
                e = dict(os.environ); e.pop('FAILN', 0)
                if k: e['FAILN'] = str(k)
                if m: e['FAILM'] = m
                r = subprocess.run([p[:-3]], env=e, capture_output=True, text=True); paths += 1
                v = dict(x.split('=') for x in r.stderr.split() if '=' in x)
                if r.returncode or v.get('alloc', '0') != v.get('free', '0'): return f'WRONG {o} fail={k}{m} rc={r.returncode} {r.stderr[:80]}'
                if k == 0: total = int(v.get('req', 0))
            if k == total: break
            k += 1
    os.remove(p[:-3])
    return f'native (requests {total}, failure paths {paths})'
for n, t in cases.items(): print(f'{n:28s} {run(n, t)}', flush=True)
