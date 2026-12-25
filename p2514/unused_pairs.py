"""Uncalled functions over every type shape, beside each kind of used code.
usage: unused.py NEWLANGC [OTHER]  - checks that the C compiles; with OTHER also that C which compiled there is unchanged."""
import subprocess, sys, itertools, os, tempfile
N = [os.path.abspath(p) for p in sys.argv[1:]]
os.chdir(tempfile.mkdtemp())
D = '''struct P { x: i32, y: bool }
struct Q { s: P, z: usize }
struct H { h: HeapArray<u16>, n: usize }
struct HH { a: H, k: u8 }
sum S { A, B(u32) }
sum T { C(P), E(S) }
sum G { J(HeapArray<u32>), K(H) }
struct L { t: S, u: u8 }
struct V { o: Option<u64>, u: u8 }
struct W { o: Option<HeapArray<i64>>, u: u8 }
'''
decl = {l.split()[1]: l + '\n' for l in D.splitlines()}
need = {'P': 'P', 'Q': 'PQ', 'H': ['H'], 'HH': ['H', 'HH'], 'S': 'S', 'T': 'PST', 'G': ['H', 'G'], 'L': 'SL', 'V': 'V', 'W': 'W'}
import re
def decls(s):
    names = set()
    for w in re.findall(r'\w+', s):
        if w in need: names |= set(need[w])
    return ''.join(v for k, v in decl.items() if k in names)
base = ['u8', 'usize', 'bool', 'i64', 'P', 'Q', 'H', 'HH', 'S', 'T', 'G', 'L', 'V', 'W', 'HeapArray<u8>', 'HeapArray<P>', 'HeapArray<S>', 'Array<u8,3>', 'Array<P,2>', 'Array<S,2>', 'Array<Array<u16,2>,3>']
types0 = base + [f'Option<{b}>' for b in base] + [f'span<read,{b}>' for b in base] + [f'span<write,{b}>' for b in base[:6]] + [f'Option<span<read,{b}>>' for b in base] + [f'ref<read,{b}>' for b in base] + [f'ref<write,{b}>' for b in base[:9]]
heap = 'HeapArray'
def drop(t):
    if t.startswith(('ref', 'span', 'Option<span')) or not any(h in t for h in ('Heap', 'H', 'G', 'W')): return 'unit'
    if t.startswith('HeapArray'): return 'release_heap(x)'
    if t == 'H': return 'let H { h, n } = x; release_heap(h)'
    if t == 'HH': return 'let HH { a, k } = x; let H { h, n } = a; release_heap(h)'
    if t == 'W': return 'let W { o, u } = x; match o { None => { unit }, Some(h) => { release_heap(h); unit }, }'
    if t == 'G': return 'match x { G::J(h) => { release_heap(h); unit }, G::K(k) => { let H { h, n } = k; release_heap(h); unit }, }'
    if t.startswith('Option<'):
        return f'match x {{ None => {{ unit }}, Some(x) => {{ {drop(t[7:-1])}; unit }}, }}'
    return 'unit'
used = {
 'none': ('', 'unit'),
 'num': ('fn g(a: u8) -> u8 { a }', 'let q = g(u8(1)); assert(q == u8(1));'),
 'size': ('fn g(a: usize) -> usize { a }', 'let q = g(usize(1)); assert(q == usize(1));'),
 'product': ('struct Z { a: u8 }\nfn g(a: Z) -> u8 { a@a }', 'let q = g(Z { a: u8(1) }); assert(q == u8(1));'),
 'sum': ('fn g(a: Option<u16>) -> u8 { match a { None => { u8(0) }, Some(v) => { u8(1) }, } }', 'let q = g(Option<u16>::None); assert(q == u8(0));'),
 'array': ('fn g(a: span<read,u16>) -> usize { len(a) }', 'let a = Array<u16,2>{u16(1), u16(2)}; let q = loan_read(a) { |r| g(array_span(r)) }; assert(q == usize(2));'),
 'heap': ('', 'match try_heap_array<u64>(usize(3)) { None => { unit }, Some(h) => { release_heap(h); unit }, };'),
 'bool': ('fn g(a: bool) -> bool { a }', 'let q = g(true); assert(q);'),
}
import random
rng=random.Random(5)
ok=[t for t in types0 if not any(x in t for x in ('L','V','W','G','<S>','<H','HeapArray<u8>>>','read,H','read,HeapA','write,H'))or t=='Option<HeapArray<u8>>']
tot = built = refused = 0; bad = []; kinds = {}
def cc(f): return subprocess.run(['gcc-14', '-std=c17', '-Wall', '-Wextra', '-Werror', '-c', f, '-o', '/dev/null'], capture_output=True, text=True)
for (un, (g, body)), t in [(rng.choice(list(used.items())),(rng.choice(ok),rng.choice(ok))) for _ in range(1500)]:
    src = decls(t[0]+' '+t[1]) + ''.join(f'fn unused{i}(x: {u}) -> unit {{ {drop(u)} }}\n' for i,u in enumerate(t))
    for lib in (0, 1):
        s = src + (f'fn main() -> unit {{ {body} }}\n' if not lib else '') + (g.replace('fn g', 'export(c) fn g').replace('a: span', 'nonnull a: span') if lib else g) + '\n'
        if lib and un in ('none', 'heap', 'product'): continue
        if lib and un == 'sum': s = s.replace('a: Option<u16>', 'a: Option<ref<read,u16>>') if 0 else s
        open('p.nl', 'w').write(s); tot += 1; outs = []
        for n in N:
            r = subprocess.run([n, '--emit-c-library', 'p', 'p.nl'] if lib else [n, 'p.nl'], capture_output=True, text=True)
            if r.returncode: outs.append((None, r.stderr.split('\n')[0])); continue
            if not lib: open('p.c', 'w').write(r.stdout)
            c = cc('p.c'); text = re.sub('sha256:\\w+', '', open('p.c').read()); outs.append((text, c.stderr))
        if outs[0][0] is None: refused += 1; k = re.search(r'\[[\w-]+\]', outs[0][1]); kinds.setdefault(k and k[0], []).append((un, lib, t)); continue
        built += 1
        if outs[0][1]: bad.append((un, lib, t, outs[0][1].split('error:')[1][:90]))
        if len(outs) > 1 and outs[1][0] is not None and not outs[1][1] and outs[1][0] != outs[0][0]: bad.append((un, lib, t, 'CHANGED'))
        if len(outs) > 1 and outs[1][0] is None: bad.append((un, lib, t, 'NEW ACCEPT'))
print('total', tot, 'built', built, 'refused', refused, 'bad', len(bad))
for k, v in kinds.items(): print(' refused', k, len(v), v[:2])
for b in bad[:60]: print(b)
