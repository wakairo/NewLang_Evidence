#!/usr/bin/env python3
"""gaps.py NEWLANGC: the smallest right program of each gap of cycle 21 (#2557), what the compiler says, and, if it accepts, whether it gives C.
Group: I = fix in the compiler, S = change the version, L = later (below the lower limit, or in an addition), D = no gap any more."""
import os, re, subprocess, sys, tempfile
M = 'fn main() -> unit { unit }\n'
P = 'struct P { x: u8, y: u8 }\n'
D = 'struct T { d: LifetimeDomain, n: u8 }\n'
L = 'struct L { next: Option<ptr<L>>, k: u8 }\n'
C = 'struct Cell { v: u8, w: u8 }\n'
OWN = C + 'struct Own { p: ptr<Cell>, a: Allocation, d: LifetimeDomain }\nsum H { Empty, Held(Own) }\n'
POS = 'if (x > usize(0)) { unit } else { return u8(0); }; '
R = [
 ('I', '17.1, 26.14', 'read a field of a struct payload in a borrowed match', P + 'fn f(o: Option<P>) -> u8 { loan_read(o) { |r| match r { None => { u8(0) }, Some(p) => { read(p@y) }, } } }\n' + M),
 ('I', '17.1, 26.14', 'write it', P + 'sum S { No, Yes(P) }\nfn f(w: ref<write,S>) -> unit { match w { No => { unit }, Yes(p) => { store(p@x, u8(9)) }, } }\n' + M),
 ('I', '13.8, E4', 'lend a bool local', 'fn main() -> unit { let a = false; loan_write(a) { |w| store(w, true) }; assert(a); unit }\n'),
 ('I', '13.8, E4', 'lend a byte local', 'fn main() -> unit { let a = byte(u8(1)); loan_write(a) { |w| store(w, byte(u8(2))) }; unit }\n'),
 ('I', '16.3.7, 17.1', 'read a Copy field of a struct that has an owner', D + 'fn main() -> unit { let t = T { d: lifetime_domain(), n: u8(4) }; let k = t@n; let T { d, n } = t; finalize_domain(d); unit }\n'),
 ('I', '16.3.7, 17.1', 'lend that field', D + 'fn main() -> unit { let t = T { d: lifetime_domain(), n: u8(4) }; loan_write(t@n) { |w| store(w, u8(5)) }; let T { d, n } = t; finalize_domain(d); unit }\n'),
 ('I', '13.8, 17.1', 'lend the whole struct, use that field', D + 'fn main() -> unit { let t = T { d: lifetime_domain(), n: u8(4) }; let k = loan_read(t) { |r| read(r@n) }; let T { d, n } = t; finalize_domain(d); unit }\n'),
 ('I', '8.2', 'unchecked ref_from_ptr in a function that is given the ptr', L + 'fn f(p: ptr<L>, s: ref<read,LifetimeDomain>) -> u8 { let r = unchecked ref_from_ptr(read, p, s); read(r@k) }\n' + M),
 ('I', '8.2, 27.5', 'walk a list with it', L + 'fn count(h: Option<ptr<L>>, s: ref<read,LifetimeDomain>) -> usize { loop (c = h, n = usize(0)) { match c { None => { break n; }, Some(p) => { let r = unchecked ref_from_ptr(read, p, s); let x = read(r@next); if (n < usize(1000)) { continue(x, n + usize(1)); } else { break n; } }, } } }\n' + M),
 ('I', '27.9', 'end the owners that came in, and return, in a loop', P + 'fn f(n: u8, d: LifetimeDomain, p: ptr<P>, a: Allocation) -> u8 { loop (i = u8(0)) { if (i < n) { continue(i + u8(1)); } else { let v = loan_exclusive_read(d) { |w| destroy(p, w) }; finalize_domain(d); deallocate(a, erase_slot<P>(v)); return i; } } }\nfn main() -> unit { match try_allocate_one<P>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let e = into_slot<P>(raw); let d = lifetime_domain(); let p = loan_read(d) { |w| initialize(e, P { x: u8(5), y: u8(6) }, w) }; let r = f(u8(3), d, p, allocation); unit }, } }\n'),
 ('I', '27.5, 34.9', 'take the carried struct apart and build it again', D + 'fn main() -> unit { let a = T { d: lifetime_domain(), n: u8(0) }; let t = loop (i = u8(0), t = a) { if (i < u8(3)) { let T { d, n } = t; continue(i + u8(1), T { d: d, n: i }); } else { break t; } }; let T { d, n } = t; finalize_domain(d); unit }\n'),
 ('I', '27.5', 'carry unit in a loop', 'fn f() -> u8 { loop (n = u8(1), o = unit) { if (n == u8(1)) { continue(u8(3), unit); } else { break n; } } }\nfn main() -> unit { let r = f(); assert(r == u8(3)); unit }\n'),
 ('I', '13.8', 'lend a LifetimeDomain that governs nothing', 'fn main() -> unit { let d = lifetime_domain(); loan_read(d) { |s| unit }; finalize_domain(d); unit }\n'),
 ('I', '13.8, 17.4, 25.9', 'read a whole fixed Array through a ref', 'fn main() -> unit { let a = Array<u8,2>{u8(1), u8(2)}; let b = loan_read(a) { |r| read(r) }; unit }\n'),
 ('I', '13.8, 17.4', 'write a ptr local', L + 'fn f(p: ptr<L>, q: ptr<L>) -> ptr<L> { let c = p; loan_write(c) { |w| store(w, q) }; c }\n' + M),
 ('I', '18.1c, 26.12', 'a sum that carries the owner of a live root, by value', OWN + 'fn hold(o: Own) -> H { H::Held(o) }\n' + M),
 ('I', '18.1c', 'the example of 18.1c', OWN + 'fn deposit(s: ref<write,H>, o: Own) -> H { replace(s, H::Held(o)) }\n' + M),
 ('S', '19.2, 25.2a', 'consume_array', 'fn main() -> unit { let a = Array<u8,3>{u8(5), u8(6), u8(7)}; let n = u8(0); loan_write(n) { |w| consume_array(a, { |x: u8| store(w, x); unit }); unit }; assert(n == u8(7)); unit }\n'),
 ('D', '25.9, 27.5', 'the same with a span and a loop', 'fn main() -> unit { let a = Array<u8,3>{u8(5), u8(6), u8(7)}; let n = u8(0); loan_read(a) { |r| let s = array_span(r); loan_write(n) { |w| loop (i = usize(0)) { if (i < len(s)) { store(w, read(element(s, i))); continue(i + usize(1)); } else { break unit; } } } }; assert(n == u8(7)); unit }\n'),
 ('L', '25.11 (A2)', 'write an element of a span parameter, read it again', 'fn f(s: span<write,usize>, x: usize) -> u8 { ' + POS + 'if (len(s) > usize(3)) { unit } else { return u8(0); }; store(element(s, usize(1)), x); let y = read(element(s, usize(1))); let z = y - usize(1); u8(1) }\n' + M),
 ('L', '3.2c (A4)', 'the same in a HeapArray', 'fn f(x: usize) -> u8 { ' + POS + 'match try_heap_array<usize>(usize(2)) { None => { u8(3) }, Some(h) => { let y = loan_write(h) { |w| let s = array_span(w); store(element(s, usize(1)), x); read(element(s, usize(1))) }; let z = y - usize(1); release_heap(h); u8(1) }, } }\n' + M),
 ('D', '34.12', 'the same in a fixed Array', 'fn f(x: usize) -> u8 { ' + POS + 'let h = Array<usize,2>{usize(0), usize(0)}; let y = loan_write(h) { |w| let s = array_span(w); store(element(s, usize(1)), x); read(element(s, usize(1))) }; let z = y - usize(1); u8(1) }\n' + M),
 ('L', '27.5, 34.9', 'end the carried Domain, carry a new one', 'fn main() -> unit { let e = loop (i = u8(0), d = lifetime_domain()) { if (i < u8(3)) { finalize_domain(d); continue(i + u8(1), lifetime_domain()); } else { break d; } }; finalize_domain(e); unit }\n'),
 ('L', '27.4', 'choose one of two refs', 'fn f(a: ref<read,u8>, b: ref<read,u8>, c: bool) -> u8 { let r = if (c) { a } else { b }; read(r) }\n' + M),
 ('L', '34.7, 34.9 (A18)', 'the count of rounds that skip ahead (S30)', 'fn next(n: usize, i: usize) -> usize { loop (j = i) { if (j < n) { if (j % usize(7) == usize(0)) { break j; } else { continue(j + usize(1)); } } else { break n; } } }\nfn f(n: usize) -> usize { loop (i = usize(0), k = usize(0)) { let j = next(n, i); if (i > j || j >= n) { break k; } else { continue(j + usize(1), k + usize(1)); } } }\n' + M),
 ('D', '27.9, 34.8', 'the smaller one, given by return', 'fn least(a: usize, b: usize) -> usize { if (a < b) { return a; } else { unit }; b }\nfn g(a: usize, b: usize) -> usize { let m = least(a, b); a - m }\nfn h(a: usize) -> usize { g(a, usize(3)) }\nfn main() -> unit { let x = h(usize(9)); unit }\n'),
 ('D', '34.7', 'MIN / -1 taken out by one test', 'fn f(a: i32, b: i32) -> i32 { if (b == i32(0)) { return i32(0); } else { unit }; if (a == i32(-2147483648) && b == i32(-1)) { return i32(0); } else { unit }; a / b }\n' + M),
 ('D', '17.4', 'swap(m, m) in a function', 'fn sw(a: ref<write,u8>, b: ref<write,u8>) -> unit { swap(a, b) }\nfn main() -> unit { let m = u8(3); loan_write(m) { |w| sw(w, w) }; assert(m == u8(3)); unit }\n'),
]
N = os.path.abspath(sys.argv[1])
with tempfile.TemporaryDirectory() as t:
    for g, sec, name, src in R:
        p = os.path.join(t, 'a.nl'); open(p, 'w').write(src)
        r = subprocess.run([N, '--check', p], capture_output=True, text=True)
        if r.returncode: m = re.search(r'\[([A-Z0-9-]+)\]', r.stdout + r.stderr); say = m.group(1) if m else 'exit %d' % r.returncode
        else: say = 'accepted' if subprocess.run([N, '--emit-c17-to', os.path.join(t, 'a.c'), p], capture_output=True).returncode == 0 else 'accepted, NO C'
        print(f'| {g} | {sec} | {name} | {say} |')
