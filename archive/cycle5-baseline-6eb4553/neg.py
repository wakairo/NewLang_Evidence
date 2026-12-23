"""Stage A baseline negatives. usage: neg.py NEWLANGC OUTDIR"""
import sys, subprocess, os
sys.argv = [sys.argv[0], *sys.argv[1:]]
import importlib.util, io, contextlib
src = open(os.path.dirname(os.path.abspath(__file__)) + '/gen.py').read().split("WRAP = OUT")[0]
exec(src)
F = 'let OneBacking { allocation, raw } = g0; deallocate(allocation, raw); unit'
def lp(b): return main(loop(3, b))
one = lambda some: f'match try_allocate_one<u8>() {{ None => {{ unit }}, Some(g0) => {{ {some} }}, }}'
node1 = init(1, True, [0])
H = 'fn h() -> unit { %s }\n'
neg = {}
def pair(name, body, pre=''):
    neg[name+'-direct'] = pre + lp(body); neg[name+'-helper'] = pre + H % body + lp('h()')
pair('leak', one('unit'))
pair('double-free', one('let OneBacking { allocation, raw } = g0; deallocate(allocation, raw); deallocate(allocation, raw); unit'))
use = node1.replace('finalize_domain(life); unit', 'let y = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@p) }; finalize_domain(life); unit')
pair('use-after-destroy', use, S)
early = init(1, True, [0]).replace('let e0 =', 'finalize_domain(life); let e0 =', 1)
pair('early-finalize', early, S)
wrong = node1.replace('let e0 = loan_exclusive_read(life)', 'let other = lifetime_domain(); let e0 = loan_exclusive_read(other)').replace('finalize_domain(life)', 'finalize_domain(other); finalize_domain(life)')
pair('wrong-domain', wrong, S)
for sh in (True, False):
    for n in (2, 3):
        t = init(n, sh, list(range(n))[::-1])
        d = 'shared' if sh else 'separate'
        neg[f'nest{n}-{d}-early-finalize'] = S + main(t.replace(f'let e{n-1} =', f'finalize_domain(life{"" if sh else 0}); let e{n-1} =', 1))
        if not sh: neg[f'nest{n}-{d}-wrong-domain'] = S + main(t.replace(f'let x0 = loan_read(life0)', 'let x0 = loan_read(life1)'))
        neg[f'nest{n}-{d}-skip-free'] = S + main(t.replace('deallocate(al0, f0);', '', 1) if False else ''.join(t.rsplit('deallocate(al0, f0);', 1)) if False else t[:t.index('assert(x0')] + t[t.index('assert(x0'):].replace('deallocate(al0, f0);', '', 1))
# loop bound from a parameter: zero times
for nm, b, pre in (('raw', raw(1, [0]), ''), ('node', node1, S)):
    for k in (0, 1, 3):
        for st in ('direct', 'helper'):
            bb = b if st == 'direct' else 'h()'
            neg[f'pos-{nm}-param-{st}-{k}'] = pre + (H % b if st == 'helper' else '') + 'fn f(n: usize) -> usize { loop (i = usize(0)) { if (i < n) { %s; continue(i + usize(1)); } else { break i; } } }\n' % bb + main(f'let r = f(usize({k})); assert(r == usize({k})); unit')
for n, t in neg.items():
    p = f'{OUT}/{n}.nl'; open(p, 'w').write(t)
    q = subprocess.run([NL, p], capture_output=True, text=True)
    print(f'{n:34s} {"accepted" if q.returncode == 0 else q.stderr.strip().split(".nl:")[-1][:130]}')
