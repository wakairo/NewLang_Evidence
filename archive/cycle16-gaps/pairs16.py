#!/usr/bin/env python3
"""pairs16.py NEWLANGC [ID…]: the rows added in cycle 16 (#2558), one right program and one wrong twin for each; the older rows are in cycle15-gaps/pairs.py.

M1 to M7 are the rows of Track M (#2546, issuecomment-8094576939); the wrong twin differs in one place and must be refused."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cycle15-gaps'))
from pairs import M, ask  # noqa: E402
BUMP = 'fn bump(r: ref<write,u32>, by: u32) -> bool { let old = read(r); if (old <= u32(1000) && by <= u32(1000)) { store(r, old + by); true } else { false } }\n'
RING = 'struct Ring { head: usize, count: usize }\n'
HEAP = 'fn f(c: bool) -> u8 { match try_heap_array<u8>(usize(6)) { None => { u8(0) }, Some(d) => { let o = if (c) { Option<HeapArray<u8>>::Some(d) } else { release_heap(d); Option<HeapArray<u8>>::None }; match o { None => { u8(0) }, Some(e) => { let x = loan_read(e) { |r| read(element(array_span(r), usize(%d))) }; release_heap(e); x }, } }, } }\n'
ARM = 'struct R { a: usize, b: usize }\nfn f(x: u32, c: bool) -> R { if (c) { R { a: usize(x), b: usize(1) } } else { R { a: usize(2), b: %s } } }\nfn main() -> unit { let r = f(u32(1), true); assert(r@a == usize(1)); unit }\n'
MATCH = 'fn main() -> unit { let a = Array<Option<u8>,2>{Option<u8>::None, Option<u8>::Some(u8(3))}; let x = loan_read(a) { |r| match element(array_span(r), usize(%d)) { None => { u8(0) }, Some(v) => { read(v) }, } }; unit }\n'
P = {
    'G7 a value built in an arm from a conversion': (ARM % 'usize(3)', ARM % 'u8(3)'),
    'M1 consume_array': ('fn main() -> unit { let a = Array<u8,2>{u8(1),u8(2)}; consume_array(a, { |v: u8| unit }); unit }\n',
                         'fn main() -> unit { let a = Array<u8,2>{u8(1),u8(2)}; consume_array(a, { |v: u8| v }); unit }\n'),
    'M2 iN, the upper bound of b in a <= b': ('fn f(a: i32, l: u8) -> i32 { let b = i32(l); if (a <= b) { a + i32(1) } else { a } }\n' + M,
                                              'fn f(a: i32, l: u8) -> i32 { let b = i32(l); if (a >= b) { a + i32(1) } else { a } }\n' + M),
    'M3 an element given to a function': (BUMP + 'fn go(s: span<write,u32>, k: usize) -> bool { if (k < len(s)) { bump(element(s, k), u32(1)) } else { false } }\n' + M,
                                          BUMP + 'fn go(s: span<write,u32>, k: usize) -> bool { if (k <= len(s)) { bump(element(s, k), u32(1)) } else { false } }\n' + M),
    'M4 Some after a field was written, None without': (
        RING + 'fn get(q: ref<write,Ring>) -> Option<usize> { let c = read(q@count); if (c > usize(0)) { store(q@count, c - usize(1)); Option<usize>::Some(c) } else { Option<usize>::None } }\n' + M,
        RING + 'fn get(q: ref<write,Ring>) -> Option<usize> { let c = read(q@count); if (c >= usize(0)) { store(q@count, c - usize(1)); Option<usize>::Some(c) } else { Option<usize>::None } }\n' + M),
    'M5 match on an element': (MATCH % 1, MATCH % 2),
    'M6 len(s) written twice (added later)': ('fn f(s: span<read,u8>) -> i32 { let n = if (len(s) < usize(100)) { i32(len(s)) } else { i32(100) }; i32(-7) * n }\n' + M,
                                              'fn f(s: span<read,u8>) -> i32 { let n = if (len(s) < usize(100)) { i32(100) } else { i32(len(s)) }; i32(-7) * n }\n' + M),
    'M7 None and Some(d) joined, the length after (added later)': (HEAP % 2 + M, HEAP % 6 + M)}

if __name__ == '__main__':
    print('| row | right | wrong |\n| --- | --- | --- |')
    for k, (a, b) in P.items():
        if len(sys.argv) < 3 or k.split()[0] in sys.argv[2:]: print(f'| {k} | {ask(sys.argv[1], a)} | {ask(sys.argv[1], b)} |')
