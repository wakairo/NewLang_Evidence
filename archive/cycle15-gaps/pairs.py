#!/usr/bin/env python3
"""pairs.py NEWLANGC [ID…]: one right program and one wrong twin for every cause of table.md (#2548, T-1).

right: allowed by Pank Minus 0.7 and its errata, or by a later addition where the row says so. wrong: one place differs and it must be refused.
Prints, for each, the verdict of --check and of the generation of C."""
import os
import re
import subprocess
import sys
import tempfile
M = 'fn main() -> unit { unit }\n'
AB = 'struct A { x: u8 }\nstruct B { a: A, k: u8 }\n'
P = {
    'G1 writer chosen by the shape': (
        'fn part(x: usize) -> usize { x / usize(5) }\nfn main() -> unit { let v = usize(37); part(v); unit }\n',
        'fn part(x: usize, y: usize) -> usize { x / y }\nfn main() -> unit { let v = usize(37); part(v, usize(0)); unit }\n'),
    'G1b the same, bool': (
        'fn same(x: bool) -> bool { x }\nfn main() -> unit { let v = usize(4) < usize(13); let a = same(v); let b = same(a); unit }\n',
        'fn same(x: bool) -> bool { x }\nfn main() -> unit { let v = usize(4) < usize(13); let a = same(v); let b = same(usize(1)); unit }\n'),
    'G2 old value named in a loop': (
        'struct S { a: u8, b: u8 }\nfn go() -> unit { let o = S { a: u8(1), b: u8(2) }; let r = loop (p = usize(0)) { if (p < usize(4)) { let v = if (p < usize(2)) { u8(6) } else { u8(9) }; let old = loan_write(o@b) { |w| replace(w, v) }; continue(p + usize(1)); } else { break p; } }; unit }\nfn main() -> unit { go() }\n',
        'struct S { a: u8, b: u8 }\nfn go() -> unit { let o = S { a: u8(1), b: u8(2) }; let r = loop (p = usize(0)) { if (p < usize(4)) { let v = if (p < usize(2)) { u8(6) } else { u8(9) }; let old = loan_write(o@b) { |w| replace(w, v) }; let z = u8(3) - old; continue(p + usize(1)); } else { break p; } }; unit }\nfn main() -> unit { go() }\n'),
    'G4 a ptr to a local value, kept': (
        'fn main() -> unit { let m = u8(38); let q = u32(3); let t = loan_read(m) { |o| ptr_from_ref(o) }; unit }\n',
        'fn main() -> unit { let m = u8(38); let q = u32(3); let t = loan_read(m) { |o| ptr_from_ref(o) }; read(t); unit }\n'),
    'G5 a unit carried by a loop': (
        'fn f() -> u8 { loop (n = u8(1), o = unit) { if (n == u8(1)) { continue(u8(3), unit); } else { break n; } } }\nfn main() -> unit { let r = f(); assert(r == u8(3)); unit }\n',
        'fn f() -> u8 { loop (n = u8(1), o = unit) { if (n == u8(1)) { continue(u8(3), u8(1)); } else { break n; } } }\nfn main() -> unit { let r = f(); assert(r == u8(3)); unit }\n'),
    'G6 an operator after if': (
        'fn main() -> unit { let c = usize(2) < usize(3); let x = if (c) { u8(1) } else { u8(2) } + u8(1); assert(x == u8(2)); unit }\n',
        'fn main() -> unit { let c = usize(2) < usize(3); let x = if (c) { u8(1) } else { u8(2) } + u8(255); assert(x == u8(0)); unit }\n'),
    'R9 between usize and mN': (
        'fn f(x: usize) -> m32 { if (x < usize(9)) { m32(x) } else { m32(0) } }\n' + M,
        'fn f(x: usize) -> m8 { if (x < usize(999)) { m8(x) } else { m8(0) } }\n' + M),
    'R10 addr in a function': (
        'fn same(p: ptr<u8>, q: ptr<u8>) -> bool { let a = addr(p); let b = addr(q); a == b }\n' + M,
        'fn same(p: ptr<u8>, q: u8) -> bool { let a = addr(p); let b = addr(q); a == b }\n' + M),
    'X1b a loop inside a loop, only left': (
        'fn f() -> u8 { loop () { loop () { break unit; }; break u8(3); } }\nfn main() -> unit { let r = f(); assert(r == u8(3)); unit }\n',
        'fn f() -> u8 { loop () { loop () { break unit; }; break usize(3); } }\nfn main() -> unit { let r = f(); assert(r == u8(3)); unit }\n'),
    'R1 return of a sum in a loop': (
        'fn find(s: span<read,u8>, k: u8) -> Option<usize> { loop (i = usize(0)) { if (i < len(s)) { let e = read(element(s, i)); if (e == k) { return Option<usize>::Some(i); } else { unit }; continue(i + usize(1)); } else { return Option<usize>::None; } } }\n' + M,
        'fn find(s: span<read,u8>, k: u8) -> Option<usize> { loop (i = usize(0)) { if (i <= len(s)) { let e = read(element(s, i)); if (e == k) { return Option<usize>::Some(i); } else { unit }; continue(i + usize(1)); } else { return Option<usize>::None; } } }\n' + M),
    'R2 a place that is never reached': (
        'fn f(x: usize) -> usize { if (usize(3) < usize(2)) { x + usize(1) } else { x } }\n' + M,
        'fn f(x: usize) -> usize { if (usize(2) < usize(3)) { x + usize(1) } else { x } }\n' + M),
    'R2b after an arm that always returns': (
        'fn f(x: usize) -> usize { let n = usize(2); if (n < usize(3)) { return x; } else { unit }; x + usize(1) }\n' + M,
        'fn f(x: usize) -> usize { let n = usize(3); if (n < usize(3)) { return x; } else { unit }; x + usize(1) }\n' + M),
    'R2c a loop of no rounds': (
        'fn f(p: usize) -> usize { loop (i = usize(0)) { if (i < usize(0)) { let q = p + usize(1); continue(i + usize(1)); } else { break i; } } }\n' + M,
        'fn f(p: usize) -> usize { loop (i = usize(0)) { if (i < usize(1)) { let q = p + usize(1); continue(i + usize(1)); } else { break i; } } }\n' + M),
    'R3 the same value, written twice': (
        'fn f(s: ref<read,usize>, m: usize) -> usize { if (read(s) < m) { m - read(s) } else { usize(0) } }\n' + M,
        'fn f(s: ref<write,usize>, m: usize) -> usize { if (read(s) < m) { store(s, usize(9)); m - read(s) } else { usize(0) } }\n' + M),
    'R3b the same, a conversion': (
        'fn f(s: i32, m: usize) -> usize { if (s > i32(0) && usize(s) < m) { m - usize(s) } else { usize(0) } }\n' + M,
        'fn f(s: i32, m: usize) -> usize { if (s > i32(0) && usize(s) < m) { usize(s) - m } else { usize(0) } }\n' + M),
    'R4 shift to the left': (
        'fn f(x: u32) -> u32 { x << usize(3) }\n' + M, 'fn f(x: u32) -> u32 { x << usize(32) }\n' + M),
    'R5 minus of mN': (
        'fn f(x: m32) -> m32 { -x }\n' + M, 'fn f(x: u32) -> u32 { -x }\n' + M),
    'R6 a struct inside a struct, through a ref': (
        AB + 'fn g(a: ref<write,A>) -> unit { store(a@x, u8(3)) }\nfn f(b: ref<write,B>) -> unit { g(b@a) }\n' + M,
        AB + 'fn g(a: ref<write,A>) -> unit { store(a@x, u8(3)) }\nfn f(b: ref<read,B>) -> unit { g(b@a) }\n' + M),
    'A1 a name of a type': (
        'fn w8(x: usize) -> usize { x }\n' + M, 'fn u8(x: usize) -> usize { x }\n' + M),
    'X1 a loop inside a loop': (
        'fn f(a: span<read,u8>, n: usize) -> usize { loop (i = usize(0), t = usize(0)) { if (i < n) { let c = loop (j = usize(0)) { if (j < len(a)) { continue(j + usize(1)); } else { break j; } }; continue(i + usize(1), c); } else { break t; } } }\n' + M,
        'fn f(a: span<read,u8>, n: usize) -> usize { loop (i = usize(0), t = usize(0)) { if (i < n) { let c = loop (j = usize(0)) { if (j <= len(a)) { let e = read(element(a, j)); continue(j + usize(1)); } else { break j; } }; continue(i + usize(1), c); } else { break t; } } }\n' + M),
    'X2 an owner carried by a loop': (
        'fn f(h: HeapArray<u8>, n: usize) -> HeapArray<u8> { loop (i = usize(0), g = h) { if (i < n) { continue(i + usize(1), g); } else { break g; } } }\n' + M,
        'fn f(h: HeapArray<u8>, n: usize) -> HeapArray<u8> { loop (i = usize(0), g = h) { if (i < n) { release_heap(g); continue(i + usize(1), g); } else { break g; } } }\n' + M),
    'X3 an owner taken out of a field': (
        'struct D { h: HeapArray<u8>, n: usize }\nfn f(b: ref<write,D>, g: HeapArray<u8>) -> HeapArray<u8> { replace(b@h, g) }\n' + M,
        'struct D { h: HeapArray<u8>, n: usize }\nfn f(b: ref<write,D>, g: HeapArray<u8>) -> unit { replace(b@h, g); unit }\n' + M),
    'X4 a field of a field in one step': (
        AB + 'fn f(b: B) -> u8 { b@a@x }\n' + M, AB + 'fn f(b: B) -> u8 { b@a@y }\n' + M),
    'X5 two operators in one expression': (
        'fn f(a: u8, b: u8) -> bool { if (a < u8(9) && b < u8(9)) { a + b < u8(12) } else { false } }\n' + M,
        'fn f(a: u8, b: u8) -> bool { a + b < u8(12) }\n' + M),
    'R8 one of the same owner, from both arms': tuple(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'r8-{x}.nl')).read() for x in ('right', 'wrong')),
}


def ask(nl, s):
    with tempfile.NamedTemporaryFile('w', suffix='.nl') as f:
        f.write(s)
        f.flush()
        out = []
        for o in (['--check'], []):
            q = subprocess.run([nl, *o, f.name], capture_output=True, text=True)
            m = re.search(r'\[([A-Z0-9-]+)\]', q.stderr)
            out.append('ok' if not q.returncode else m[1] if m else 'CRASH')
    return out[0] if out[0] != 'ok' else 'ok, C ok' if out[1] == 'ok' else 'ok, C ' + out[1]


if __name__ == '__main__':
    print('| cause | right | wrong |\n| --- | --- | --- |')
    for k, v in P.items():
        if v and (len(sys.argv) < 3 or k.split()[0] in sys.argv[2:]):
            print(f'| {k} | {ask(sys.argv[1], v[0])} | {ask(sys.argv[1], v[1])} |')
