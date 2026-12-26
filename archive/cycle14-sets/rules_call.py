#!/usr/bin/env python3
"""rules_call.py NEWLANGC: one right and one wrong unit for each rule of declarations and calls of C functions (#2535).

Only CHECK. The text is section 31.2 of the draft (Evidence ef72c52e, m2531_extern_c/spec.patch), with the ruling in #2531 issuecomment-8087137607.
A pair says something when the right unit is accepted. 'Not chosen' rules are features the version leaves out: accepting one is not a false acceptance."""
import re
import subprocess
import sys
O = 'extern(c) type Obj;\n'
U = 'unchecked extern(c) fn '
M = 'fn main() -> unit { unit }\n'
use = lambda t, r='usize', p='x: ' + 'usize', a='x': f'fn f({p}) -> {r} {{ {t}({a}) }}\n'
R = [  # name, right, wrong
 ('unchecked is written', U + 'c1(x: usize) -> usize;\n' + use('c1'), 'extern(c) fn c1(x: usize) -> usize;\n' + use('c1')),
 ('no body', U + 'c1(x: usize) -> usize;\n', U + 'c1(x: usize) -> usize { x }\n'),
 ('the arguments have the declared type', U + 'c1(x: usize) -> usize;\n' + use('c1'), U + 'c1(x: u8) -> usize;\n' + use('c1')),
 ('the number of arguments', U + 'c1(x: usize) -> usize;\n' + use('c1'), U + 'c1(x: usize, y: usize) -> usize;\n' + use('c1')),
 ('the result has the declared type', U + 'c1(x: usize) -> usize;\n' + use('c1'), U + 'c1(x: usize) -> u8;\n' + use('c1')),
 ('read is not enough for write', U + 'c1(s: span<read,u8>) -> usize;\nfn f(s: span<read,u8>) -> usize { c1(s) }\n', U + 'c1(s: span<write,u8>) -> usize;\nfn f(s: span<read,u8>) -> usize { c1(s) }\n'),
 ('write is enough for read', U + 'c1(s: span<read,u8>) -> usize;\nfn f(s: span<write,u8>) -> usize { c1(s) }\n', U + 'c1(s: span<read,u32>) -> usize;\nfn f(s: span<write,u8>) -> usize { c1(s) }\n'),
 ('read object to write', O + U + 'c1(l: ref<read,Obj>) -> usize;\nfn f(l: ref<read,Obj>) -> usize { c1(l) }\n', O + U + 'c1(l: ref<write,Obj>) -> usize;\nfn f(l: ref<read,Obj>) -> usize { c1(l) }\n'),
 ('two C types are different', O + 'extern(c) type Two;\n' + U + 'c1(l: ref<read,Obj>) -> usize;\nfn f(l: ref<read,Obj>) -> usize { c1(l) }\n', O + 'extern(c) type Two;\n' + U + 'c1(l: ref<read,Obj>) -> usize;\nfn f(l: ref<read,Two>) -> usize { c1(l) }\n'),
 ('no value of a C type: parameter', O + 'fn f(l: ref<read,Obj>) -> usize { usize(1) }\n', O + 'fn f(l: Obj) -> usize { usize(1) }\n'),
 ('no value of a C type: field', O + 'struct S { a: u8 }\n', O + 'struct S { a: Obj }\n'),
 ('no value of a C type: result', O + U + 'c1(x: usize) -> usize;\n', O + U + 'c1(x: usize) -> Obj;\n'),
 ('no value of a C type: element', O + U + 'c1(x: ref<read,Array<u8,2>>) -> usize;\n', O + U + 'c1(x: ref<read,Array<Obj,2>>) -> usize;\n'),
 ('no span of a C type', O + U + 'c1(x: span<read,u8>) -> usize;\n', O + U + 'c1(x: span<read,Obj>) -> usize;\n'),
 ('no Option of a C type', O + U + 'c1(x: Option<span<read,u8>>) -> usize;\n', O + U + 'c1(x: Option<Obj>) -> usize;\n'),
 ('no read of a C type', O + U + 'c1(l: ref<read,Obj>) -> usize;\nfn f(l: ref<read,Obj>) -> usize { c1(l) }\n', O + 'fn f(l: ref<read,Obj>) -> usize { let y = read(l);\n usize(1) }\n'),
 ('no field of a C type', O + U + 'c1(l: ref<read,Obj>) -> usize;\nfn f(l: ref<read,Obj>) -> usize { c1(l) }\n', O + 'fn f(l: ref<read,Obj>) -> usize { read(l@size) }\n'),
 ('no pointer from a C type', O + U + 'c1(l: ref<read,Obj>) -> usize;\nfn f(l: ref<read,Obj>) -> usize { c1(l) }\n', O + 'fn f(l: ref<read,Obj>) -> usize { let p = ptr_from_ref(l);\n usize(1) }\n'),
 ('swap of a C type', O + U + 'c1(l: ref<write,Obj>) -> usize;\nfn f(l: ref<write,Obj>) -> usize { c1(l) }\n', O + 'fn f(l: ref<write,Obj>, m: ref<write,Obj>) -> usize { swap(l, m);\n usize(1) }\n'),
 ('entry: a C type needs nonnull', O + U + 'c1(l: ref<read,Obj>) -> usize;\nexport(c) fn f(nonnull l: ref<read,Obj>) -> usize { c1(l) }\n', O + U + 'c1(l: ref<read,Obj>) -> usize;\nexport(c) fn f(l: ref<read,Obj>) -> usize { c1(l) }\n'),
 ('no nonnull on a C function', U + 'c1(s: span<read,u8>) -> usize;\n', U + 'c1(nonnull s: span<read,u8>) -> usize;\n'),
 ('no cstr on a C function', U + 'c1(s: span<read,u8>) -> usize;\n', U + 'c1(cstr s: span<read,u8>) -> usize;\n'),
 ('no struct by value', 'struct S { a: u8 }\n' + U + 'c1(x: u8) -> usize;\n', 'struct S { a: u8 }\n' + U + 'c1(x: S) -> usize;\n'),
 ('no struct result', 'struct S { a: u8 }\n' + U + 'c1(x: u8) -> u8;\n', 'struct S { a: u8 }\n' + U + 'c1(x: u8) -> S;\n'),
 ('no Option result', U + 'c1(x: u8) -> u8;\n', U + 'c1(x: u8) -> Option<u8>;\n'),
 ('no owner', U + 'c1(x: span<write,u8>) -> u8;\n', U + 'c1(x: HeapArray<u8>) -> u8;\n'),
 ('no owner as a result', U + 'c1(x: usize) -> u8;\n', U + 'c1(x: usize) -> Option<HeapArray<u8>>;\n'),
 ('no borrowed result', U + 'c1(x: usize) -> u8;\n', O + U + 'c1(x: usize) -> ref<read,Obj>;\n'),
 ('no type parameters', U + 'c1(x: usize) -> u8;\n', U + 'c1<T>(x: usize) -> u8;\n'),
 ('one name, two functions', U + 'c1(x: usize) -> u8;\n' + U + 'c2(x: usize) -> u8;\n', U + 'c1(x: usize) -> u8;\n' + U + 'c1(x: usize) -> u8;\n'),
 ('one name, C and Pank', U + 'c1(x: usize) -> u8;\nfn c2(x: usize) -> u8 { u8(1) }\n', U + 'c1(x: usize) -> u8;\nfn c1(x: usize) -> u8 { u8(1) }\n'),
 ('one C function, two declarations', 'unchecked extern(c, puts2) fn c1(x: usize) -> u8;\nunchecked extern(c, puts2) fn c2(x: usize) -> u8;\n', 'unchecked extern(c, puts2) fn c1(x: usize) -> u8;\nunchecked extern(c, puts2) fn c1(x: usize) -> u8;\n'),
 ('another C name leaves read alone', 'unchecked extern(c, read) fn c_read(x: usize) -> usize;\nfn f(r: ref<read,u8>) -> u8 { read(r) }\n', 'unchecked extern(c) fn read(x: usize) -> usize;\nfn f(r: ref<read,u8>) -> u8 { read(r) }\n'),
 ('the C name is not a name of Pank', 'unchecked extern(c, puts2) fn c1(x: usize) -> usize;\n' + use('c1'), 'unchecked extern(c, puts2) fn c1(x: usize) -> usize;\n' + use('puts2')),
 ('the C name is one identifier', 'unchecked extern(c, puts2) fn c1(x: usize) -> usize;\n', 'unchecked extern(c, puts2 + puts3) fn c1(x: usize) -> usize;\n'),
 ('the C name is not a keyword', 'unchecked extern(c, puts2) fn c1(x: usize) -> usize;\n', 'unchecked extern(c, while) fn c1(x: usize) -> usize;\n'),
 ('the C name is not main', 'unchecked extern(c, puts2) fn c1(x: usize) -> usize;\n', 'unchecked extern(c, main) fn c1(x: usize) -> usize;\n'),
 ('a struct tag', 'extern(c, struct obj) type Obj;\n', 'extern(c, enum obj) type Obj;\n'),
 ('a tag is for types', 'unchecked extern(c, obj) fn c1(x: usize) -> usize;\n', 'unchecked extern(c, struct obj) fn c1(x: usize) -> usize;\n'),
 ('extern and type stay ordinary names', 'fn f(extern: usize, type: usize) -> usize { if (extern < type) { extern } else { type } }\n', 'fn f(extern: usize, type: usize) -> usize { type - extern }\n'),
 ('not in assert', U + 'c_ok(x: usize) -> bool;\nfn f(x: usize) -> unit { let y = c_ok(x);\n assert(y) }\n', U + 'c_ok(x: usize) -> bool;\nfn f(x: usize) -> unit { assert(c_ok(x)) }\n'),
 ('the same object twice, write', O + U + 'c1(a: ref<write,Obj>, b: ref<write,Obj>) -> usize;\nfn f(a: ref<write,Obj>, b: ref<write,Obj>) -> usize { c1(a, b) }\n', O + U + 'c1(a: ref<write,Obj>, b: ref<write,Obj>) -> usize;\nfn f(a: ref<write,Obj>, b: ref<write,Obj>) -> usize { c1(a, a) }\n'),
 ('the same object twice, one write', O + U + 'c1(a: ref<read,Obj>, b: ref<read,Obj>) -> usize;\nfn f(a: ref<write,Obj>) -> usize { c1(a, a) }\n', O + U + 'c1(a: ref<write,Obj>, b: ref<read,Obj>) -> usize;\nfn f(a: ref<write,Obj>) -> usize { c1(a, a) }\n'),
 ('the same range twice', U + 'c1(a: span<read,u8>, b: span<read,u8>) -> usize;\nfn f(a: span<write,u8>) -> usize { c1(a, a) }\n', U + 'c1(a: span<write,u8>, b: span<read,u8>) -> usize;\nfn f(a: span<write,u8>) -> usize { c1(a, a) }\n'),
 ('while it is lent', U + 'c1(a: span<write,u8>) -> usize;\nfn f(n: usize) -> usize { match try_heap_array<u8>(n) { None => { n }, Some(h) => { let k = loan_write(h) { |r| c1(array_span(r)) };\n release_heap(h);\n k }, } }\n',
  U + 'c1(a: span<write,u8>) -> usize;\nfn f(n: usize) -> usize { match try_heap_array<u8>(n) { None => { n }, Some(h) => { let k = loan_write(h) { |r| release_heap(h);\n c1(array_span(r)) };\n k }, } }\n'),
]
def ok(s):
    q = subprocess.run([sys.argv[1], '--check', '/dev/stdin'], input=s, capture_output=True, text=True)
    return q.returncode == 0, (re.search(r'\[([^]]+)\]', q.stderr) or ['', q.stderr[:60]])[1]


if __name__ == '__main__':
    T = [0, 0, 0, 0]
    print('| rule | right | wrong |\n| --- | --- | --- |')
    for n, a, b in R:
        (x, i), (y, j) = ok(a + M), ok(b + M)
        T[0] += x and not y; T[1] += not x and not y; T[2] += y; T[3] += 1
        print(f"| {n} | {'accepted' if x else i} | {'ACCEPTED' if y else j} |")
    print(f'{T[3]} rules: {T[0]} shown, {T[1]} no evidence, {T[2]} wrong ones accepted')
