#!/usr/bin/env python3
"""clauses.py NEWLANGC …: one right and one wrong program for each clause of Pank Minus 0.7 with its errata (#2570).

Four columns: CHECK of the right program, its C, its run (GCC, ASan and UBSan, the asserts in main), and what stops the wrong one.
The wrong program differs in one place. 'form' means that the wrong one was stopped because the form is unknown to the compiler, so it
is no evidence for the rule. Kind: V in the version, E by an erratum, A added later, B below what section 34 asks of the proofs."""
import collections
import os
import re
import subprocess
import sys
import tempfile
R = []
U = 'fn main() -> unit { unit }\n'


def row(sec, name, right, wrong, kind='V'): R.append((sec, name, kind, right, wrong))


def m(body): return 'fn main() -> unit { ' + body + ' unit }\n'


def two(sec, name, right, wrong, kind='V', head=''): row(sec, name, head + m(right), head + m(wrong), kind)


N = 'struct Cell { v: u8, w: u8 }\n'
OPEN = 'let OneBacking { allocation, raw } = g;'
INIT = OPEN + ' let e = into_slot<Cell>(raw); let d = lifetime_domain(); let p = loan_read(d) { |s| initialize(e, Cell { v: u8(1), w: u8(2) }, s) };'
FIN = 'let e2 = loan_exclusive_read(d) { |z| destroy(p, z) }; let r2 = erase_slot<Cell>(e2); finalize_domain(d); deallocate(allocation, r2);'
G = lambda body, h='': N + h + 'fn main() -> unit { match try_allocate_one<Cell>() { None => { unit }, Some(g) => { ' + body + ' unit }, } }\n'
AT = lambda mode, body: 'loan_read(d) { |s| let r = ref_from_ptr(' + mode + ', p, s); ' + body + ' }'
H = lambda body, h='': h + 'fn main() -> unit { match try_heap_array<u8>(usize(4)) { None => { unit }, Some(h) => { ' + body + ' unit }, } }\n'
ARR = 'let a = Array<u8,3>{u8(5), u8(6), u8(7)}; '
SM = 'sum S { None0, One(u8), Two(u16) }\n'

# 3. allocation, storage, slot, lifetime
row('3.2, 3.2a', 'an exact grant is released once', G(OPEN + 'deallocate(allocation, raw);'), G(OPEN + 'deallocate(allocation, raw); deallocate(allocation, raw);'))
row('3.2a', 'nothing is left when the grant is given back', G(INIT + FIN), G(INIT + FIN.replace('deallocate(allocation, r2);', '')))
row('3.4', 'slot and storage, there and back', G(OPEN + 'let e = into_slot<Cell>(raw); let r = erase_slot<Cell>(e); deallocate(allocation, r);'), G(OPEN + 'let e = into_slot<u16>(raw); let r = erase_slot<u16>(e); deallocate(allocation, r);').replace('Cell { v: u8, w: u8 }', 'Cell { v: u8 }'))
row('3.2b', 'two roots that point to each other', 'struct L { next: Option<ptr<L>>, k: u8 }\nfn main() -> unit { match try_allocate_one<L>() { None => { unit }, Some(g) => { ' + OPEN + ' let e = into_slot<L>(raw); let d = lifetime_domain(); let p = loan_read(d) { |s| initialize(e, L { next: Option<ptr<L>>::None, k: u8(3) }, s) }; loan_read(d) { |s| let r = ref_from_ptr(write, p, s); store(r@next, Option<ptr<L>>::Some(p)) }; let k = loan_read(d) { |s| let r = ref_from_ptr(read, p, s); match read(r@next) { None => { u8(0) }, Some(q) => { let t = ref_from_ptr(read, q, s); read(t@k) }, } }; assert(k == u8(3)); let e2 = loan_exclusive_read(d) { |z| destroy(p, z) }; let r2 = erase_slot<L>(e2); finalize_domain(d); deallocate(allocation, r2); unit }, } }\n',
    'struct L { next: Option<ptr<L>>, k: u8 }\nfn main() -> unit { match try_allocate_one<L>() { None => { unit }, Some(g) => { ' + OPEN + ' let e = into_slot<L>(raw); let d = lifetime_domain(); let p = loan_read(d) { |s| initialize(e, L { next: Option<ptr<L>>::None, k: u8(3) }, s) }; loan_read(d) { |s| let r = ref_from_ptr(write, p, s); store(r@next, Option<ptr<L>>::Some(p)) }; let e2 = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = loan_read(d) { |s| let r = ref_from_ptr(read, p, s); read(r@k) }; let r2 = erase_slot<L>(e2); finalize_domain(d); deallocate(allocation, r2); unit }, } }\n')
row('3.2c', 'HeapArray: made, used, released', H('loan_write(h) { |w| store(element(array_span(w), usize(3)), u8(9)) }; let x = loan_read(h) { |r| read(element(array_span(r), usize(0))) }; assert(x == u8(0)); release_heap(h);'), H('loan_write(h) { |w| store(element(array_span(w), usize(4)), u8(9)) }; release_heap(h);'), 'A')
row('3.2c', 'HeapArray in a struct', H('let t = T { b: h, n: usize(1) }; let T { b, n } = t; release_heap(b);', 'struct T { b: HeapArray<u8>, n: usize }\n'), H('let t = T { b: h, n: usize(1) }; let T { b, n } = t;', 'struct T { b: HeapArray<u8>, n: usize }\n'), 'A')
row('3.3, 24.1', 'storage_len', G(OPEN + 'let n = loan_read(raw) { |s| storage_len(s) }; assert(n > usize(0)); deallocate(allocation, raw);'), G(OPEN + 'let n = storage_len(raw); deallocate(allocation, raw);'))
row('24.1b', 'a raw byte written, then read', G(OPEN + 'loan_read(raw) { |s| storage_write_byte(s, usize(0), byte(u8(7))); let b = storage_read_byte(s, usize(0)); assert(u8(b) == u8(7)); unit }; deallocate(allocation, raw);').replace('assert(u8(b) == u8(7))', 'let c = u8(b); assert(c == u8(7))'), G(OPEN + 'loan_read(raw) { |s| let b = storage_read_byte(s, usize(0)); unit }; deallocate(allocation, raw);'))
row('24.2', 'raw bytes copied, with overlap', G(OPEN + 'loan_read(raw) { |s| storage_write_byte(s, usize(0), byte(u8(7))); copy_raw_bytes(s, usize(1), s, usize(0), usize(1)); let b = storage_read_byte(s, usize(1)); let c = u8(b); assert(c == u8(7)); unit }; deallocate(allocation, raw);'), G(OPEN + 'loan_read(raw) { |s| copy_raw_bytes(s, usize(1), s, usize(0), usize(2)); unit }; deallocate(allocation, raw);'))
# 4. properties and value-use
two('4.2, 4.7', 'a Copy value is used two times; an owner is not', 'let a = u8(1); let b = a; let c = a; assert(b == c);', 'let a = lifetime_domain(); let b = a; let c = a; finalize_domain(b); finalize_domain(c);')
two('4.3', 'what cannot be discarded must be ended', 'let a = lifetime_domain(); finalize_domain(a);', 'let a = lifetime_domain();')
two('4.9', 'unit', 'let a = unit; f(a);', 'let a = unit; f(u8(1));', head='fn f(x: unit) -> unit { x }\n')
# 5. numbers
for w, lo, hi in (('i8', -128, 127), ('i32', -2 ** 31, 2 ** 31 - 1), ('i64', -2 ** 63, 2 ** 63 - 1), ('u8', 0, 255), ('u64', 0, 2 ** 64 - 1), ('usize', 0, 2 ** 64 - 1)):
    two('5.1, 5.2', f'{w}: + - * at the ends', f'let a = {w}({hi - 1}) + {w}(1); assert(a == {w}({hi})); let b = {w}({lo + 1}) - {w}(1); assert(b == {w}({lo})); let c = {w}(9) * {w}(9); assert(c == {w}(81));', f'let a = {w}({hi}) + {w}(1);')
two('5.1a', 'byte and u8', 'let a = byte(u8(200)); let b = u8(a); assert(b == u8(200));', 'let a = byte(u16(200));')
two('5.2', 'comparisons, signed', 'let a = i8(-1); let b = i8(1); assert(a < b); assert(b >= a); assert(a != b);', 'let a = i8(-1); let b = i16(1); assert(a < b);')
two('5.3', 'mN: + - * == !=', 'let a = m8(200) + m8(100); assert(a == m8(44)); let b = m8(1) - m8(2); assert(b == m8(255)); let c = m8(16) * m8(17); assert(c == m8(16)); assert(a != b);', 'let a = m8(200); let b = m8(100); assert(a < b);')
row('5.3', 'mN: unary minus', 'fn f(x: m8) -> m8 { -x }\n' + m('let a = f(m8(1)); assert(a == m8(255));'), 'fn f(x: u8) -> u8 { -x }\n' + U)
two('5.4', 'signed / and %, toward zero', 'let a = i8(-7) / i8(2); assert(a == i8(-3)); let b = i8(-7) % i8(2); assert(b == i8(-1)); let c = i8(-128) % i8(-1); assert(c == i8(0));', 'let c = i8(-128) / i8(-1);')
row('5.4', 'the divisor is not zero', 'fn f(a: u8, b: u8) -> u8 { if (b != u8(0)) { a / b } else { a } }\n' + m('let x = f(u8(9), u8(2)); assert(x == u8(4));'), 'fn f(a: u8, b: u8) -> u8 { a / b }\n' + U)
row('5.5', '>>', 'fn f(a: u8, n: usize) -> u8 { if (n < usize(8)) { a >> n } else { a } }\n' + m('let x = f(u8(130), usize(1)); assert(x == u8(65));'), 'fn f(a: u8, n: usize) -> u8 { if (n < usize(9)) { a >> n } else { a } }\n' + U)
row('5.5', '<<', 'fn f(a: u8, n: usize) -> u8 { if (n < usize(8)) { a << n } else { a } }\n' + m('let x = f(u8(130), usize(1)); assert(x == u8(4));'), 'fn f(a: u8, n: usize) -> u8 { if (n < usize(9)) { a << n } else { a } }\n' + U)
row('5.6', 'a conversion that keeps the value', 'fn f(a: i32) -> u8 { if (a >= i32(0) && a < i32(256)) { u8(a) } else { u8(0) } }\n' + m('let x = f(i32(255)); assert(x == u8(255));'), 'fn f(a: i32) -> u8 { if (a >= i32(0) && a < i32(257)) { u8(a) } else { u8(0) } }\n' + U)
row('5.6', 'usize and mN', 'fn f(a: usize) -> usize { if (a < usize(256)) { let b = m8(a) + m8(1); usize(b) } else { a } }\n' + m('let x = f(usize(255)); assert(x == usize(0));'), 'fn f(a: usize) -> m8 { if (a < usize(257)) { m8(a) } else { m8(0) } }\n' + U, 'E')
two('6.1, 6.2', 'literals fit their type', 'let a = u8(255); let b = i8(-128); let c = true; assert(c);', 'let a = u8(256);')
# 7, 8
row('7.4', '&& and || stop early', 'fn f(a: u8, b: u8) -> bool { b != u8(0) && { a / b } > u8(1) }\n' + m('let x = f(u8(9), u8(0)); let y = f(u8(9), u8(2)); assert(y); let z = if (x) { u8(1) } else { u8(0) }; assert(z == u8(0));'), 'fn f(a: u8, b: u8) -> bool { { a / b } > u8(1) && b != u8(0) }\n' + U)
row('7.1', 'the order of evaluation', 'fn set(r: ref<write,u8>, v: u8) -> u8 { replace(r, v) }\nstruct P { a: u8, b: u8 }\n' + m('let x = u8(1); let p = loan_write(x) { |w| P { a: set(w, u8(2)), b: set(w, u8(3)) } }; assert(p@a == u8(1)); assert(p@b == u8(2)); assert(x == u8(3));'), 'fn set(r: ref<write,u8>, v: u8) -> u8 { replace(r, v) }\nstruct P { a: u8, b: u8 }\n' + m('let x = u8(1); let p = loan_read(x) { |w| P { a: set(w, u8(2)), b: set(w, u8(3)) } };'))
row('8.4', 'assert gives a fact', 'fn f(a: u8, b: u8) -> u8 { assert(b <= a); a - b }\n' + m('let x = f(u8(3), u8(1)); assert(x == u8(2));'), 'fn f(a: u8, b: u8) -> u8 { assert(a <= b); a - b }\n' + U)
row('8.2', 'unchecked ref_from_ptr', 'struct L { next: Option<ptr<L>>, k: u8 }\nfn f(p: ptr<L>, s: ref<read,LifetimeDomain>) -> u8 { let r = unchecked ref_from_ptr(read, p, s); read(r@k) }\n' + U, 'struct L { next: Option<ptr<L>>, k: u8 }\nfn f(p: ptr<L>, s: ref<read,LifetimeDomain>) -> unit { let r = unchecked ref_from_ptr(write, p, s); store(r@k, u8(1)) }\n' + U)
# 9 to 14
row('9.1', 'addr', 'fn f(p: ptr<u8>, q: ptr<u8>) -> bool { let a = addr(p); let b = addr(q); a == b }\n' + U, 'fn f(p: ptr<u8>, q: u8) -> bool { let a = addr(p); let b = addr(q); a == b }\n' + U)
row('10.1', 'ptr to ref needs the root alive', G(INIT + 'let x = ' + AT('read', 'read(r@w)') + '; assert(x == u8(2)); ' + FIN), G(INIT + FIN + 'let x = ' + AT('read', 'read(r@w)') + ';'))
row('10.1', 'ptr to ref needs its own domain', G(INIT + 'let o = lifetime_domain(); let x = ' + AT('read', 'read(r@w)') + '; finalize_domain(o); ' + FIN), G(INIT + 'let o = lifetime_domain(); let x = ' + AT('read', 'read(r@w)').replace('(d)', '(o)') + '; finalize_domain(o); ' + FIN))
two('10.2, 13.8', 'ref to ptr, and loan_read_ptr', 'let a = u8(3); let p = loan_read(a) { |r| ptr_from_ref(r) }; let x = loan_read_ptr(p) { |r| read(r) }; assert(x == u8(3));', 'let a = u8(3); let p = loan_read(a) { |r| ptr_from_ref(r) }; let x = read(p);')
two('11.1', 'a ref does not leave its loan', 'let a = u8(3); let x = loan_read(a) { |r| read(r) }; assert(x == u8(3));', 'let a = u8(3); let r = loan_read(a) { |r| r }; let x = read(r);')
two('11.2', 'two refs may write one place', 'let a = u8(3); loan_write(a) { |r| let q = r; store(q, u8(4)); store(r, u8(5)) }; assert(a == u8(5));', 'let a = u8(3); loan_read(a) { |r| let q = r; store(q, u8(4)) };')
two('11.4', 'write is weakened to read', 'let a = u8(3); let x = loan_write(a) { |w| f(w) }; assert(x == u8(3));', 'let a = u8(3); let x = loan_read(a) { |w| g(w) };', head='fn f(r: ref<read,u8>) -> u8 { read(r) }\nfn g(r: ref<write,u8>) -> u8 { read(r) }\n')
row('12, 13.4', 'only the exclusive loan ends a root', G(INIT + FIN), G(INIT + FIN.replace('loan_exclusive_read', 'loan_read')))
row('13.5', 'no ref lives while the root ends', G(INIT + FIN), G(INIT + 'let e2 = loan_read(d) { |s| let r = ref_from_ptr(read, p, s); loan_exclusive_read(d) { |z| let q = destroy(p, z); let t = read(r@v); q } }; let r2 = erase_slot<Cell>(e2); finalize_domain(d); deallocate(allocation, r2);'))
row('13.5a, 34.1', 'a write ends the old fact', 'fn f(r: ref<write,u8>) -> u8 { store(r, u8(5)); let a = read(r); a + u8(250) }\n' + m('let x = u8(1); let y = loan_write(x) { |w| f(w) }; assert(y == u8(255));'), 'fn f(r: ref<write,u8>, n: u8) -> u8 { store(r, u8(5)); store(r, n); let a = read(r); a + u8(250) }\n' + U)
row('13.5c', 'a call that writes ends the old fact', 'fn g(r: ref<write,u8>) -> unit { store(r, u8(9)) }\nfn f(r: ref<write,u8>) -> u8 { g(r); let a = read(r); a + u8(246) }\n' + m('let x = u8(1); let y = loan_write(x) { |w| f(w) }; assert(y == u8(255));'), 'fn g(r: ref<write,u8>, n: u8) -> unit { store(r, n) }\nfn f(r: ref<write,u8>, n: u8) -> u8 { store(r, u8(9)); g(r, n); let a = read(r); a + u8(246) }\n' + U)
row('14.2, 27.1a', 'take gives the value and the empty slot', G(INIT + 'let e2 = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); assert(old@w == u8(2)); empty }; let r2 = erase_slot<Cell>(e2); finalize_domain(d); deallocate(allocation, r2);'), G(INIT + 'let e2 = loan_exclusive_read(d) { |z| let (old, empty, more) = take(p, z); empty }; let r2 = erase_slot<Cell>(e2); finalize_domain(d); deallocate(allocation, r2);'))
row('14.5, 14.6', 'a domain is moved, and ended when empty', G(INIT + 'let d1 = d; let e2 = loan_exclusive_read(d1) { |z| destroy(p, z) }; let r2 = erase_slot<Cell>(e2); finalize_domain(d1); deallocate(allocation, r2);'), G(INIT + 'finalize_domain(d); let e2 = loan_exclusive_read(d) { |z| destroy(p, z) }; let r2 = erase_slot<Cell>(e2); deallocate(allocation, r2);'))
# 16 to 18
two('16.1', 'a struct is taken apart as a whole', 'let c = Cell { v: u8(1), w: u8(2) }; let Cell { v, w } = c; assert(w == u8(2));', 'let c = Cell { v: u8(1), w: u8(2) }; let Cell { v } = c;', head=N)
two('16.1', 'other names when taken apart', 'let c = Cell { v: u8(1), w: u8(2) }; let Cell { v: a, w: b } = c; assert(b == u8(2));', 'let c = Cell { v: u8(1), w: u8(2) }; let Cell { v: a, w: a } = c;', 'A', N)
two('16.1, 27.1', 'a name is bound once in its scope', 'let a = u8(1); let b = { let a = u8(2); a }; assert(b == u8(2)); assert(a == u8(1));', 'let a = u8(1); let a = u8(2);', 'E')
two('16.2', 'every field is given once', 'let c = Cell { w: u8(2), v: u8(1) }; assert(c@v == u8(1));', 'let c = Cell { v: u8(1), v: u8(2) };', head=N)
row('16.3.7', 'a struct that carries the owners', G(INIT + 'let o = Own { p: p, a: allocation, d: d }; let Own { p: q, a, d: e1 } = o; let e2 = loan_exclusive_read(e1) { |z| destroy(q, z) }; let r2 = erase_slot<Cell>(e2); finalize_domain(e1); deallocate(a, r2);', 'struct Own { p: ptr<Cell>, a: Allocation, d: LifetimeDomain }\n'), G(INIT + 'let o = Own { p: p, a: allocation, d: d }; let o2 = o; let Own { p: q, a, d: e1 } = o; let e2 = loan_exclusive_read(e1) { |z| destroy(q, z) }; let r2 = erase_slot<Cell>(e2); finalize_domain(e1); deallocate(a, r2);', 'struct Own { p: ptr<Cell>, a: Allocation, d: LifetimeDomain }\n'))
two('16.4', 'a struct in a struct, by value', 'let o = Out { c: Cell { v: u8(1), w: u8(2) }, k: u8(3) }; let c = f(o); assert(c@w == u8(2));', 'let o = Out { c: u8(1), k: u8(3) };', head=N + 'struct Out { c: Cell, k: u8 }\nfn f(o: Out) -> Cell { o@c }\n')
row('17.1', 'r@field, two steps by names', N + 'struct Out { c: Cell, k: u8 }\nfn f(r: ref<write,Out>) -> u8 { let c = r@c; store(c@v, u8(8)); read(c@v) }\n' + m('let o = Out { c: Cell { v: u8(1), w: u8(2) }, k: u8(3) }; let x = loan_write(o) { |w| f(w) }; assert(x == u8(8));'), N + 'struct Out { c: Cell, k: u8 }\nfn f(r: ref<read,Out>) -> unit { let c = r@c; store(c@v, u8(8)) }\n' + U)
two('17.1', 'a loan of one field', 'let c = Cell { v: u8(1), w: u8(2) }; loan_write(c@v) { |r| store(r, u8(7)) }; assert(c@v == u8(7)); assert(c@w == u8(2));', 'let c = Cell { v: u8(1), w: u8(2) }; loan_write(c@x) { |r| store(r, u8(7)) };', head=N)
two('17.4', 'replace gives the old value', 'let a = u8(1); let b = loan_write(a) { |w| replace(w, u8(2)) }; assert(b == u8(1)); assert(a == u8(2));', 'let a = u8(1); let b = loan_write(a) { |w| replace(w, u16(2)) };')
two('17.4', 'swap, also of one place', 'let a = u8(1); let b = u8(2); loan_write(a) { |x| loan_write(b) { |y| swap(x, y); swap(x, x) } }; assert(a == u8(2)); assert(b == u8(1));', 'let a = u8(1); let b = u8(2); loan_write(a) { |x| loan_read(b) { |y| swap(x, y) } };')
row('17.4', 'store must not drop an owner', 'fn f(r: ref<write,u8>) -> unit { store(r, u8(1)) }\n' + m('let a = u8(3); loan_write(a) { |w| f(w) }; assert(a == u8(1));'), 'sum T { No, Held(LifetimeDomain) }\nfn f(r: ref<write,T>) -> unit { store(r, T::No) }\n' + U)
row('18.1', 'a function is found wherever it stands', 'fn a(x: u8) -> u8 { b(x) }\nfn b(x: u8) -> u8 { x }\n' + m('let x = a(u8(4)); assert(x == u8(4));'), 'fn a(x: u8) -> u8 { b(x, x) }\nfn b(x: u8) -> u8 { x }\n' + U)
row('18.1, 34.8', 'a body that is never used is checked', 'fn a(x: u8) -> u8 { x / u8(2) }\n' + U, 'fn a(x: u8) -> u8 { x + u8(1) }\n' + U)
row('18.1', 'a recursive function', 'fn r(n: u8) -> u8 { if (n == u8(0)) { u8(0) } else { r(n - u8(1)) } }\n' + m('let x = r(u8(3)); assert(x == u8(0));'), 'fn r(n: u8) -> u8 { if (n == u8(0)) { u8(0) } else { r(n - u8(2)) } }\n' + U, 'B')
row('18.1a, 18.4', 'a ref is given openly', 'fn f(r: ref<write,Cell>) -> unit { store(r@v, u8(9)) }\n' + N + m('let c = Cell { v: u8(1), w: u8(2) }; loan_write(c) { |w| f(w) }; assert(c@v == u8(9));'), 'fn f(r: ref<write,Cell>) -> unit { store(r@v, u8(9)) }\n' + N + m('let c = Cell { v: u8(1), w: u8(2) }; f(c);'))
row('18.1c', 'an owner is put into a place of its caller', G(INIT + 'let t = T::No; let o = Own { p: p, a: allocation, d: d }; let old = loan_write(t) { |w| put(w, o) }; match old { No => { unit }, Held(o3) => { let Own { p: q3, a: a3, d: d3 } = o3; let e3 = loan_exclusive_read(d3) { |z| destroy(q3, z) }; let r3 = erase_slot<Cell>(e3); finalize_domain(d3); deallocate(a3, r3) }, }; match t { No => { unit }, Held(o4) => { let Own { p: q4, a: a4, d: d4 } = o4; let e4 = loan_exclusive_read(d4) { |z| destroy(q4, z) }; let r4 = erase_slot<Cell>(e4); finalize_domain(d4); deallocate(a4, r4) }, };', 'struct Own { p: ptr<Cell>, a: Allocation, d: LifetimeDomain }\nsum T { No, Held(Own) }\nfn put(s: ref<write,T>, o: Own) -> T { replace(s, T::Held(o)) }\n'), G(INIT + 'let t = T::No; let o = Own { p: p, a: allocation, d: d }; let old = loan_write(t) { |w| put(w, o) }; match old { No => { unit }, Held(o3) => { let Own { p: q3, a: a3, d: d3 } = o3; let e3 = loan_exclusive_read(d3) { |z| destroy(q3, z) }; let r3 = erase_slot<Cell>(e3); finalize_domain(d3); deallocate(a3, r3) }, };', 'struct Own { p: ptr<Cell>, a: Allocation, d: LifetimeDomain }\nsum T { No, Held(Own) }\nfn put(s: ref<write,T>, o: Own) -> T { replace(s, T::Held(o)) }\n'))
row('18.1d', 'a grant through a relay', G('let k = keep(g); let OneBacking { allocation, raw } = k; deallocate(allocation, raw);', 'fn keep(x: OneBacking) -> OneBacking { let y = x; y }\n'), G('let k = keep(g); let OneBacking { allocation, raw } = g; deallocate(allocation, raw);', 'fn keep(x: OneBacking) -> OneBacking { let y = x; y }\n'))
OWN = 'struct Own { p: ptr<Cell>, a: Allocation, d: LifetimeDomain }\n'
SAME = lambda t, pre='', c='c': N + OWN + f'fn go(c: bool) -> unit {{ match try_allocate_one<Cell>() {{ None => {{ unit }}, Some(g) => {{ {INIT} let o = Own {{ p: p, a: allocation, d: d }}; {t} let Own {{ p: q, a, d: e1 }} = k; let e2 = loan_exclusive_read(e1) {{ |z| destroy(q, z) }}; let r2 = erase_slot<Cell>(e2); finalize_domain(e1); deallocate(a, r2) }}, }} }}\n' + m('go(true); go(false);')
row('18.1e, 27.3', 'both arms give the same live root', SAME('let k = if (c) { o } else { o };'), SAME('let k = if (c) { let j = o; o } else { o };'))
row('18.1e', 'one of two grants, the other one released', N + 'fn main() -> unit { match try_allocate_one<Cell>() { None => { unit }, Some(g) => { match try_allocate_one<Cell>() { None => { ' + OPEN + ' deallocate(allocation, raw) }, Some(h) => { go(true, g, h) }, } }, } }\nfn go(c: bool, g: OneBacking, h: OneBacking) -> unit { let k = if (c) { let OneBacking { allocation: a, raw: r } = h; deallocate(a, r); g } else { let OneBacking { allocation: a, raw: r } = g; deallocate(a, r); h }; let OneBacking { allocation, raw } = k; deallocate(allocation, raw) }\n', N + 'fn go(c: bool, g: OneBacking, h: OneBacking) -> unit { let k = if (c) { let OneBacking { allocation: a, raw: r } = h; deallocate(a, r); g } else { h }; let OneBacking { allocation, raw } = k; deallocate(allocation, raw) }\n' + U)
row('18.7', 'the caller sees the write', 'fn f(r: ref<write,u8>) -> unit { store(r, u8(5)) }\n' + m('let a = u8(200); loan_write(a) { |w| f(w) }; let b = a + u8(250); assert(b == u8(255));'), 'fn f(r: ref<write,u8>) -> unit { store(r, u8(6)) }\n' + m('let a = u8(1); loan_write(a) { |w| f(w) }; let b = a + u8(250);'))
# 19, 21, 23
two('19.1', 'a block is an expression with its own scope', 'let a = { let b = u8(3); b }; assert(a == u8(3));', 'let a = { let b = u8(3); b }; assert(b == u8(3));')
row('19.1, 27.9', 'return leaves the function', 'fn f(a: u8) -> u8 { if (a > u8(9)) { return u8(9); } else { unit }; a + u8(1) }\n' + m('let x = f(u8(200)); assert(x == u8(9)); let y = f(u8(9)); assert(y == u8(10));'), 'fn f(a: u8) -> u8 { if (a > u8(9)) { return u16(9); } else { unit }; a + u8(1) }\n' + U)
row('19.2, 25.2a', 'consume_array', m(ARR + 'let n = u8(0); loan_write(n) { |w| consume_array(a, { |x: u8| store(w, x); unit }); unit }; assert(n == u8(7));'), m(ARR + 'consume_array(a, { |x: u8| x });'))
row('21.4a', 'a struct with a type parameter', 'struct Box<T> { x: T, n: u8 }\nfn f(b: Box<usize>) -> usize { b@x }\n' + m('let b = Box<usize> { x: usize(70000), n: u8(1) }; let x = f(b); assert(x == usize(70000));'), 'struct Box<T> { x: T, n: u8 }\nfn f(b: Box<usize>) -> usize { b@x }\n' + m('let b = Box<u8> { x: u8(7), n: u8(1) }; let x = f(b);'))
row('21.8', 'the reserved names', 'fn f(u9: u8) -> u8 { u9 }\n' + m('let x = f(u8(1)); assert(x == u8(1));'), 'fn f(u8: u8) -> u8 { u16(1) }\n'.replace('u16(1)', 'u8') + U)
row('21.8', 'the words of the grammar', 'fn f(fun: u8) -> u8 { fun }\n' + U, 'fn f(fn: u8) -> u8 { u8(1) }\n' + U)
# 25. arrays and spans
two('25.2b', 'an array, copied', ARR + 'let b = a; loan_write(b) { |w| store(element(array_span(w), usize(0)), u8(9)) }; let x = loan_read(a) { |r| read(element(array_span(r), usize(0))) }; assert(x == u8(5));', 'let a = Array<u8,3>{u8(5), u8(6)};')
two('25.2b', 'an array through a function', ARR + 'let b = f(a); let x = loan_read(b) { |r| read(element(array_span(r), usize(2))) }; assert(x == u8(7));', 'let a = Array<u8,2>{u8(5), u8(6)}; let b = f(a);', head='fn f(a: Array<u8,3>) -> Array<u8,3> { a }\n')
two('25.6', 'an element inside the range', ARR + 'let x = loan_read(a) { |r| read(element(array_span(r), usize(2))) }; assert(x == u8(7));', ARR + 'let x = loan_read(a) { |r| read(element(array_span(r), usize(3))) };')
row('25.2b, 26.14', 'match on an element', 'fn main() -> unit { let a = Array<Option<u8>,2>{Option<u8>::None, Option<u8>::Some(u8(3))}; let x = loan_read(a) { |r| match element(array_span(r), usize(1)) { None => { u8(0) }, Some(v) => { read(v) }, } }; assert(x == u8(3)); unit }\n', 'fn main() -> unit { let a = Array<Option<u8>,2>{Option<u8>::None, Option<u8>::Some(u8(3))}; let x = loan_read(a) { |r| match element(array_span(r), usize(1)) { None => { u8(0) }, Some(v) => { store(v, u8(1)); u8(1) }, } }; unit }\n')
two('25.7', 'subspan', ARR + 'let x = loan_read(a) { |r| let s = subspan(array_span(r), usize(1), usize(2)); read(element(s, usize(1))) }; assert(x == u8(7));', ARR + 'let x = loan_read(a) { |r| let s = subspan(array_span(r), usize(1), usize(2)); read(element(s, usize(2))) };')
row('25.6, 25.11', 'a span given to a function', 'fn f(s: span<read,u8>, i: usize) -> u8 { if (i < len(s)) { read(element(s, i)) } else { u8(0) } }\n' + m(ARR + 'let x = loan_read(a) { |r| f(array_span(r), usize(1)) }; assert(x == u8(6));'), 'fn f(s: span<read,u8>, i: usize) -> u8 { if (i <= len(s)) { read(element(s, i)) } else { u8(0) } }\n' + U, 'A')
row('25.6a', 'copy_elements', 'fn f(t: span<write,u8>, s: span<read,u8>) -> unit { if (len(t) == len(s)) { copy_elements(t, s) } else { unit } }\n' + m('let b = Array<u8,3>{u8(0), u8(0), u8(0)}; ' + ARR + 'loan_read(a) { |r| loan_write(b) { |w| f(array_span(w), array_span(r)) } }; let x = loan_read(b) { |r| read(element(array_span(r), usize(2))) }; assert(x == u8(7));'), 'fn f(t: span<write,u8>, s: span<read,u8>) -> unit { copy_elements(t, s) }\n' + U, 'A')
two('25.8', 'a write span is weakened to read', ARR + 'let x = loan_write(a) { |w| f(array_span(w)) }; assert(x == usize(3));', ARR + 'loan_read(a) { |r| store(element(array_span(r), usize(0)), u8(1)) };', head='fn f(s: span<read,u8>) -> usize { len(s) }\n')
two('25.11', 'a span does not leave its loan', ARR + 'let x = loan_read(a) { |r| len(array_span(r)) }; assert(x == usize(3));', ARR + 'let s = loan_read(a) { |r| array_span(r) }; let x = len(s);')
# 26. sums
two('26.1, 26.9', 'a sum and its match', 'let s = S::Two(u16(300)); let x = match s { None0 => { u16(0) }, One(a) => { u16(a) }, Two(b) => { b }, }; assert(x == u16(300));', 'let s = S::Two(u16(300)); let x = match s { None0 => { u16(0) }, One(a) => { u16(a) }, };', head=SM)
two('26.3', 'a constructor of the sum itself', 'let s = S::One(u8(3)); let x = match s { None0 => { u8(0) }, One(a) => { a }, Two(b) => { u8(1) }, }; assert(x == u8(3));', 'let s = S::Three(u8(3));', head=SM)
two('26.10, 26.13', 'Variant(_)', 'let s = Option<u8>::Some(u8(3)); let x = match s { Some(_) => { u8(1) }, None => { u8(0) }, }; assert(x == u8(1));', 'let s = Option<LifetimeDomain>::Some(lifetime_domain()); let x = match s { Some(_) => { u8(1) }, None => { u8(0) }, };')
two('26.2', 'Result', 'let r = f(u8(0)); let x = match r { Ok(a) => { a }, Err(e) => { u8(9) }, }; assert(x == u8(9));', 'let r = f(u8(0)); let x = match r { Ok(a) => { a }, Err(e) => { e }, };', head='fn f(a: u8) -> Result<u8,usize> { if (a == u8(0)) { Result<u8,usize>::Err(usize(1)) } else { Result<u8,usize>::Ok(a) } }\n')
two('26.8, 26.14', 'the payload is changed in its place', 'let s = Option<u8>::Some(u8(3)); loan_write(s) { |w| match w { None => { unit }, Some(p) => { store(p, u8(4)) }, } }; let x = match s { None => { u8(0) }, Some(a) => { a }, }; assert(x == u8(4));', 'let s = Option<u8>::Some(u8(3)); loan_read(s) { |w| match w { None => { unit }, Some(p) => { store(p, u8(4)) }, } };')
two('26.7, 26.17', 'the ref of a payload ends when the sum is replaced', 'let s = Option<u8>::Some(u8(3)); let x = loan_write(s) { |w| match w { None => { u8(0) }, Some(p) => { read(p) }, } }; loan_write(s) { |w| store(w, Option<u8>::None) }; assert(x == u8(3));', 'let s = Option<u8>::Some(u8(3)); let x = loan_write(s) { |w| match w { None => { u8(0) }, Some(p) => { store(w, Option<u8>::None); read(p) }, } };')
two('26.12, 26.26', 'an owner in a sum', 'let t = T::Held(lifetime_domain()); match t { No => { unit }, Held(d) => { finalize_domain(d) }, };', 'let t = T::Held(lifetime_domain()); match t { No => { unit }, Held(d) => { unit }, };', head='sum T { No, Held(LifetimeDomain) }\n')
row('26.26a', 'an Option of a HeapArray', H('let o = Option<HeapArray<u8>>::Some(h); match o { None => { unit }, Some(k) => { release_heap(k) }, };'), H('let o = Option<HeapArray<u8>>::Some(h); match o { None => { unit }, Some(k) => { unit }, };'), 'A')
two('26.27', 'a sum in a sum', 'let s = Option<Option<u8>>::Some(Option<u8>::Some(u8(3))); let x = match s { None => { u8(0) }, Some(t) => { match t { None => { u8(1) }, Some(a) => { a }, } }, }; assert(x == u8(3));', 'let s = Option<Option<u8>>::Some(u8(3));')
row('26.30, 26.31', 'return early from a match', 'fn g(a: Option<u8>) -> Option<u8> { let v = match a { Some(x) => { x }, None => { return Option<u8>::None; }, }; Option<u8>::Some(v / u8(2)) }\n' + m('let r = g(Option<u8>::Some(u8(8))); let x = match r { None => { u8(0) }, Some(y) => { y }, }; assert(x == u8(4));'), 'fn g(a: Option<u8>) -> Option<u8> { let v = match a { Some(x) => { x }, None => { return u8(0); }, }; Option<u8>::Some(v / u8(2)) }\n' + U)
# 27. control flow
row('27.4', 'if gives a value; its arms have one type', 'fn f(c: bool) -> u8 { if (c) { u8(1) } else { u8(2) } }\n' + m('let x = f(false); assert(x == u8(2));'), 'fn f(c: bool) -> u8 { if (c) { u8(1) } else { u16(2) } }\n' + U)
row('27.4', 'an if in the else block; no else if', 'fn f(a: u8) -> u8 { if (a == u8(1)) { u8(10) } else { if (a == u8(2)) { u8(20) } else { u8(30) } } }\n' + m('let x = f(u8(2)); assert(x == u8(20));'), 'fn f(a: u8) -> u8 { if (a == u8(1)) { u8(10) } else if (a == u8(2)) { u8(20) } else { u8(30) } }\n' + U)
row('27.3', 'an owner is used up on all ways or on none', 'fn f(c: bool) -> unit { let d = lifetime_domain(); if (c) { finalize_domain(d) } else { finalize_domain(d) } }\n' + m('f(true); f(false);'), 'fn f(c: bool) -> unit { let d = lifetime_domain(); if (c) { finalize_domain(d) } else { unit } }\n' + U)
row('27.4, 34.12', 'a place that is never reached', 'fn f(a: usize) -> usize { let n = usize(2); if (n < usize(3)) { return a; } else { unit }; a + usize(1) }\n' + m('let x = f(usize(4)); assert(x == usize(4));'), 'fn f(a: usize) -> usize { let n = usize(3); if (n < usize(3)) { return a; } else { unit }; a + usize(1) }\n' + U)
row('27.5 to 27.7', 'loop, continue, break', 'fn f(n: u8) -> u8 { loop (i = u8(0), s = u8(0)) { if (i < n && s < u8(200)) { continue(i + u8(1), s + u8(2)); } else { break s; } } }\n' + m('let x = f(u8(9)); assert(x == u8(18));'), 'fn f(n: u8) -> u8 { loop (i = u8(0), s = u8(0)) { if (i < n) { continue(i + u8(1), s + u8(2)); } else { break s; } } }\n' + U)
row('27.5', 'an owner carried by a loop', 'fn f(n: u8) -> unit { let d = loop (i = u8(0), d = lifetime_domain()) { if (i < n) { continue(i + u8(1), d); } else { break d; } }; finalize_domain(d) }\n' + m('f(u8(3));'), 'fn f(n: u8) -> unit { let d = loop (i = u8(0), d = lifetime_domain()) { if (i < n) { finalize_domain(d); continue(i + u8(1), d); } else { break d; } }; finalize_domain(d) }\n' + U)
row('27.6', 'the outer owner stays the same in each round', 'fn f(n: u8) -> unit { let d = lifetime_domain(); loop (i = u8(0)) { if (i < n) { continue(i + u8(1)); } else { break unit; } }; finalize_domain(d) }\n' + m('f(u8(3));'), 'fn f(n: u8) -> unit { let d = lifetime_domain(); loop (i = u8(0)) { if (i < n) { finalize_domain(d); continue(i + u8(1)); } else { break unit; } } }\n' + U)
row('27.5', 'a loop with unit among its values', 'fn f() -> u8 { loop (n = u8(1), o = unit) { if (n == u8(1)) { continue(u8(3), unit); } else { break n; } } }\n' + m('let r = f(); assert(r == u8(3));'), 'fn f() -> u8 { loop (n = u8(1), o = unit) { if (n == u8(1)) { continue(u8(3), u8(1)); } else { break n; } } }\n' + U)
row('27.5', 'a loop in a loop', 'fn f(n: u8) -> u8 { loop (i = u8(0)) { if (i < n) { let j = loop (k = u8(0)) { if (k < u8(3)) { continue(k + u8(1)); } else { break k; } }; continue(i + u8(1)); } else { break i; } } }\n' + m('let x = f(u8(3)); assert(x == u8(3));'), 'fn f(n: u8) -> u8 { loop (i = u8(0)) { if (i < n) { let j = loop (k = u8(0)) { if (k < u8(3)) { continue(k + u16(1)); } else { break k; } }; continue(i + u8(1)); } else { break i; } } }\n' + U, 'B')
row('27.8', 'a loop does not fall through', 'fn f() -> u8 { loop () { return u8(1); } }\n' + m('let x = f(); assert(x == u8(1));'), 'fn f() -> u8 { loop () { u8(1) } }\n' + U)
row('27.9', 'return from a loop, everything ended', 'fn f(n: u8) -> u8 { let d = lifetime_domain(); loop (i = u8(0)) { if (i < n) { continue(i + u8(1)); } else { finalize_domain(d); return i; } } }\n' + m('let x = f(u8(3)); assert(x == u8(3));'), 'fn f(n: u8) -> u8 { let d = lifetime_domain(); loop (i = u8(0)) { if (i < n) { continue(i + u8(1)); } else { return i; } } }\n' + U)
# 28, 31, 34
row('28.1', 'a unit without main is checked', 'fn f(a: u8) -> u8 { a }\n', 'fn f(a: u8) -> u8 { g(a) }\n')
row('28.2', 'one name, one declaration', 'fn f(a: u8) -> u8 { a }\nfn g(a: u8) -> u8 { a }\n' + U, 'fn f(a: u8) -> u8 { a }\nfn f(a: u8) -> u8 { a }\n' + U)
row('31.1', 'export(c)', 'export(c) fn f(nonnull s: span<read,u8>, d: u8) -> u8 { if (len(s) > usize(0)) { read(element(s, usize(0))) } else { d } }\n' + U, 'export(c) fn f(nonnull s: span<read,u8>, d: LifetimeDomain) -> u8 { finalize_domain(d); u8(0) }\n' + U, 'A')
row('31.2', 'extern(c)', 'unchecked extern(c) fn twice(x: i32) -> i32;\nexport(c) fn f(a: i32) -> i32 { twice(a) }\n' + U, 'unchecked extern(c) fn twice(x: i32) -> i32;\nexport(c) fn f(a: u8) -> i32 { twice(a) }\n' + U, 'A')
row('34.7', 'the bounds go through + - * /', 'fn f(a: u8, b: u8) -> u8 { if (a < u8(100) && b <= u8(3)) { let c = a / u8(2); let d = c * u8(4); let e = d + b; e + u8(50) } else { u8(0) } }\n' + m('let x = f(u8(99), u8(3)); assert(x == u8(249));'), 'fn f(a: u8, b: u8) -> u8 { if (a < u8(100) && b <= u8(3)) { let c = a / u8(2); let d = c * u8(4); let e = d + b; e + u8(60) } else { u8(0) } }\n' + U)
row('34.1', 'one value, two names', 'fn f(a: u8, b: u8) -> u8 { let c = a; if (b <= c) { a - b } else { u8(0) } }\n' + m('let x = f(u8(3), u8(1)); assert(x == u8(2));'), 'fn f(a: u8, b: u8) -> u8 { let c = b; if (b <= c) { a - b } else { u8(0) } }\n' + U)
row('34.1', 'a value read two times, nothing written between', 'fn f(s: ref<read,usize>, m: usize) -> usize { if (read(s) < m) { m - read(s) } else { usize(0) } }\n' + U, 'fn f(s: ref<write,usize>, m: usize) -> usize { if (read(s) < m) { store(s, usize(9)); m - read(s) } else { usize(0) } }\n' + U)
FORM = re.compile(r'P2-|UNSUPPORTED|EXPECTED-EXPRESSION|UNKNOWN-CALLEE|P1-|CRASH|INTERNAL')


def code(q): return (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or ['', f'CRASH {q.returncode}'])[1]


def ask(nl, right, wrong):
    with tempfile.TemporaryDirectory() as d:
        f = d + '/a.nl'; open(f, 'w').write(right); go = lambda *a: subprocess.run(a, capture_output=True, text=True, timeout=100)
        q = go(nl, '--check', f); out = ['yes' if not q.returncode else code(q), '', '', '']
        if not q.returncode:
            main_in = 'fn main' in right and 'export(c)' not in right
            stop = 'fn main' not in right  # nothing of it can be run, so no C is asked for
            open(d + '/h.h', 'w').write('#include <stdint.h>\nint32_t twice(int32_t);\n')
            q = go(nl, f) if main_in else go(nl, '--emit-c-library', d + '/a', f, *(['--c-header', d + '/h.h'] if 'extern(c)' in right else [])); out[1] = 'not asked' if stop else 'yes' if not q.returncode else 'NO ' + code(q)
            if stop: out[2] = 'not asked'
            elif not q.returncode:
                if main_in: open(d + '/a.c', 'w').write(q.stdout)
                g = go('gcc', '-std=c17', '-O1', '-Wall', '-Wextra', '-Werror', *(['-fsanitize=address,undefined', '-fno-sanitize-recover=all', d + '/a.c', '-o', d + '/a'] if main_in else ['-c', d + '/a.c', '-o', d + '/a.o']))
                if g.returncode: out[2] = 'NO, the C does not compile'
                elif not main_in or 'assert(' not in right and right.endswith(U): out[2] = 'compiles'
                else: x = go(d + '/a'); out[2] = 'yes' if not x.returncode and not x.stderr else f'NO {x.returncode}'
        open(f, 'w').write(wrong); q = go(nl, '--check', f)
        out[3] = '**ACCEPTED**' if not q.returncode else code(q) + (' (form)' if FORM.search(code(q)) and 'fn g(' not in wrong and 'g(a)' not in wrong else '')
    return out


def main():
    want = [a for a in sys.argv[1:] if not os.path.exists(a)]; nls = [a for a in sys.argv[1:] if os.path.exists(a)]
    for nl in nls:
        T = collections.Counter(); print(f'\n## {os.path.basename(nl)}\n\n| section | kind | clause | CHECK | C | run | the wrong one stops at |\n| --- | --- | --- | --- | --- | --- | --- |')
        for sec, name, kind, a, b in R:
            if want and not any(w in sec + ' ' + name for w in want): continue
            o = ask(nl, a, b); print(f'| {sec} | {kind} | {name} | ' + ' | '.join(o) + ' |'); T[kind, 'rows'] += 1
            T[kind, 'CHECK'] += o[0] == 'yes'; T[kind, 'C'] += o[1] in ('yes', 'not asked'); T[kind, 'run'] += o[2] in ('yes', 'compiles', 'not asked'); T[kind, 'stopped by the rule'] += '(form)' not in o[3] and 'ACC' not in o[3]
            T[kind, 'all four'] += o[0] == 'yes' and o[1] in ('yes', 'not asked') and o[2] in ('yes', 'compiles', 'not asked') and '(form)' not in o[3] and 'ACC' not in o[3]
        H = ('rows', 'CHECK', 'C', 'run', 'stopped by the rule', 'all four'); print('\n| kind | ' + ' | '.join(H) + ' |\n|' + ' --- |' * 7)
        for k in 'VEAB': print(f'| {k} | ' + ' | '.join(str(T[k, h]) for h in H) + ' |')


if __name__ == '__main__': main()
