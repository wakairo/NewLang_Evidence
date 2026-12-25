"""Random copy_elements programs against a Python model.
usage: fuzz.py NEWLANGC SEED COUNT"""
import random, subprocess, sys, os, tempfile
N, seed, count = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
rng = random.Random(seed)
L = 6
class P:
    def __init__(s):
        s.fresh = 0; s.bad = False; s.loops = 0; s.helpers = set()
    def name(s, p):
        s.fresh += 1; return f'{p}{s.fresh}'
def u(n): return f'usize({n})'
FN = {
 'eq': 'fn eq(a: span<write,u8>, b: span<read,u8>) -> unit { if (len(a) == len(b)) { copy_elements(a, b); } else { }; }\n',
 'fit': 'fn fit(a: span<write,u8>, b: span<read,u8>) -> unit { let n = len(b); if (n <= len(a)) { copy_elements(subspan(a, usize(0), n), b); } else { }; }\n',
 'low': 'fn low(a: span<write,u8>, b: span<read,u8>) -> unit { let n = if (len(a) < len(b)) { len(a) } else { len(b) }; copy_elements(subspan(a, usize(0), n), subspan(b, usize(0), n)); }\n',
 'at': 'fn at(a: span<write,u8>, i: usize, b: span<read,u8>) -> unit { let n = len(b); if (i <= len(a)) { let room = len(a) - i; if (n <= room) { copy_elements(subspan(a, i, n), b); } else { }; } else { }; }\n',
}
def move(m, d, s, n): m[d:d+n] = m[s:s+n]
def ops(p, m, depth, live=True):
    out = []
    for _ in range(rng.randint(1, 4)):
        k = rng.random()
        n = rng.randint(0, L); d = rng.randint(0, L - n); s = rng.randint(0, L - n)
        if k < .25:
            i, v = rng.randrange(L), rng.randrange(8)
            out.append(f'store(element(s, {u(i)}), u8({v}));'); m[i] = v if live else m[i]
        elif k < .5:
            out.append(f'copy_elements(subspan(s, {u(d)}, {u(n)}), subspan(s, {u(s)}, {u(n)}));')
            if live: move(m, d, s, n)
        elif k < .7:
            f = rng.choice(list(FN)); p.helpers.add(f); o = rng.randint(0, L); s2 = rng.randint(0, L - o)
            A, B = f'subspan(s, {u(d)}, {u(n)})', f'subspan(s, {u(s2)}, {u(o)})'
            if f == 'at':
                i = rng.randint(0, 3); out.append(f'at({A}, {u(i)}, {B});')
                if live and i <= n and o <= n - i: move(m, d + i, s2, o)
            else:
                out.append(f'{f}({A}, {B});')
                if live and f == 'eq' and n == o: move(m, d, s2, o)
                if live and f == 'fit' and o <= n: move(m, d, s2, o)
                if live and f == 'low': move(m, d, s2, min(n, o))
        elif k < .85:
            i = rng.randrange(L); a, b = p.name('k'), p.name('v')
            out.append(f'let {a} = usize(read(element(s, {u(i)}))); let {b} = read(element(s, {a}));')
            if live and m[i] >= L: p.bad = True
            if p.bad: return out
        elif depth < 2:
            if p.loops or rng.random() < .5:
                i, v = rng.randrange(L), rng.randrange(8); t = p.name('c')
                a, b = list(m), list(m); c = m[i] < v
                x = ops(p, a, depth + 1, live and c)
                y = [] if p.bad else ops(p, b, depth + 1, live and not c)
                out.append(f'let {t} = read(element(s, {u(i)})); if ({t} < u8({v})) {{ {" ".join(x)} }} else {{ {" ".join(y)} }};')
                m[:] = a if c else b
            else:
                r = rng.randint(1, 3); i = p.name('i'); p.loops += 1; state = rng.getstate(); before = p.fresh
                x = ops(p, m, depth + 1, live)
                after = rng.getstate()
                for _ in range(r - 1):
                    if p.bad: break
                    rng.setstate(state); p.fresh = before; x2 = ops(p, m, depth + 1, live)
                    x = x2 if len(' '.join(x2)) > len(' '.join(x)) else x
                rng.setstate(after); p.loops -= 1
                out.append(f'loop ({i} = usize(0)) {{ if ({i} < {u(r)}) {{ {" ".join(x)} continue({i} + usize(1)); }} else {{ break unit; }} }};')
            if p.bad: return out
    return out
stat = dict(run=0, rejected=0, bad_rejected=0); wrong = 0
work = tempfile.mkdtemp(); os.chdir(work)
for k in range(count):
    p = P(); m = [rng.randrange(8) for _ in range(L)]; start = list(m)
    body = ops(p, m, 0)
    end = '' if p.bad else ' '.join(f'let e{i} = read(element(s, {u(i)})); assert(e{i} == u8({v}));' for i, v in enumerate(m))
    src = ''.join(FN[h] for h in sorted(p.helpers)) + f'fn main() -> unit {{ let a = Array<u8,{L}>{{{", ".join(f"u8({v})" for v in start)}}}; loan_write(a) {{ |r| let s = array_span(r); {" ".join(body)} {end} }}; }}\n'
    open('p.nl', 'w').write(src)
    e = subprocess.run([N, 'p.nl'], capture_output=True, text=True)
    if e.returncode:
        if 'error(precision)' not in e.stderr or 'SPAN-COPY' in e.stderr: wrong += 1; print('ODD', seed, k, e.stderr[:200]); open(f'odd{k}.nl','w').write(src)
        stat['bad_rejected' if p.bad else 'rejected'] += 1; continue
    if p.bad: wrong += 1; print('ACCEPTED', work, k); open(f'acc{k}.nl','w').write(src); continue
    open('p.c', 'w').write(e.stdout)
    g = subprocess.run(['gcc-14', '-std=c17', '-O1', '-fsanitize=address,undefined', '-Wall', '-Wextra', '-Werror', 'p.c', '-o', 'p'], capture_output=True, text=True)
    r = g.returncode or subprocess.run(['./p'], capture_output=True).returncode
    stat['run'] += 1
    if r: wrong += 1; print('WRONG', work, k, g.stderr[:200]); open(f'wrong{k}.nl','w').write(src)
print(seed, stat, 'wrong', wrong)
