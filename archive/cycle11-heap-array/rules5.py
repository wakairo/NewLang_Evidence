#!/usr/bin/env python3
"""rules5.py NEWLANGC: places where HeapArray may and may not stand (spec 3.2c of DI-050, #2509). The first program of a pair must run, the second must be refused.

A refusal counts only when its twin runs. The expected results are read from the text of the specification, not from a compiler."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cycle9-next-set'))
import measure as m9  # noqa: E402

S = 'struct S { data: HeapArray<u8>, used: usize }\nfn end(t: S) -> unit { let S { data, used } = t; release_heap(data) }\n'
two = lambda x, h='', e='release_heap(a); release_heap(b)': (h + 'fn main() -> unit { match try_heap_array<u8>(usize(3)) { None => { unit }, Some(a) => { match try_heap_array<u8>(usize(5)) '
                                                           '{ None => { release_heap(a) }, Some(b) => {\n ' + x + '\n ' + e + ' }, } }, } }\n')
st = lambda x: two('let s = S { data: a, used: usize(0) }; let t = S { data: b, used: usize(1) };\n ' + x, S, 'end(s); end(t)')
one = lambda x, h='': h + 'fn main() -> unit { match try_heap_array<u8>(usize(3)) { None => { unit }, Some(b) => {\n ' + x + ' }, } }\n'
idx = 'let z = array_span(p); if (usize(0) < len(z)) { store(element(z, usize(0)), u8(1)) } else { unit }'
RULES = [
    ('swap two owners', two(f'loan_write(a) {{ |p| loan_write(b) {{ |q| {idx} }} }};'), two('loan_write(a) { |p| loan_write(b) { |q| swap(p, q) } };')),
    ('replace an owner', two(f'loan_write(a) {{ |p| {idx} }};'), two('let o = loan_write(a) { |p| replace(p, b) };', e='release_heap(a); release_heap(o)')),
    ('store over an owner', two(f'loan_write(a) {{ |p| {idx} }};'), two('loan_write(a) { |p| store(p, b) };', e='release_heap(a)')),
    ('replace a field that owns', st('let o = loan_write(s) { |p| replace(p@used, usize(2)) };'), two('let s = S { data: a, used: usize(0) }; let o = loan_write(s) { |p| replace(p@data, b) };', S, 'end(s); release_heap(o)')),
    ('replace through a function', st('let o = loan_write(s) { |p| put(p, usize(2)) };').replace(S, S + 'fn put(p: ref<write,S>, v: usize) -> unit { store(p@used, v) }\n'),
     two('let s = S { data: a, used: usize(0) }; let o = loan_write(s) { |p| put(p, b) };', S + 'fn put(p: ref<write,S>, v: HeapArray<u8>) -> HeapArray<u8> { replace(p@data, v) }\n', 'end(s); release_heap(o)')),
    ('swap two products that own', st('loan_write(s) { |p| loan_write(t) { |q| swap(p@used, q@used) } };'), st('loan_write(s) { |p| loan_write(t) { |q| swap(p, q) } };')),
    ('swap two fields that own', st('loan_write(s) { |p| loan_write(t) { |q| swap(p@used, q@used) } };'), st('loan_write(s) { |p| loan_write(t) { |q| swap(p@data, q@data) } };')),
    ('replace a product that owns', st('let n = loan_write(s) { |p| replace(p@used, usize(2)) };'), two('let s = S { data: a, used: usize(0) }; let o = loan_write(s) { |p| replace(p, S { data: b, used: usize(1) }) };', S, 'end(s); end(o)')),
    ('a field that owns, taken alone', one('let t = S { data: b, used: usize(0) }; let S { data: d, used } = t; release_heap(d)', S), one('let t = S { data: b, used: usize(0) }; release_heap(t@data)', S)),
    ('a ref to an owner as a parameter', one('let n = loan_read(b) { |r| f(array_span(r)) }; release_heap(b)', 'fn f(s: span<read,u8>) -> usize { len(s) }\n'),
     one('let n = loan_read(b) { |r| f(r) }; release_heap(b)', 'fn f(r: ref<read,HeapArray<u8>>) -> usize { len(array_span(r)) }\n')),
    ('an Option of an owner', one('f(Option<HeapArray<u8>>::Some(b))', 'fn f(o: Option<HeapArray<u8>>) -> unit { match o { None => { unit }, Some(b) => { release_heap(b) }, } }\n'),
     one('let t = Q { o: Option<HeapArray<u8>>::Some(b) }; let Q { o } = t; match o { None => { unit }, Some(x) => { release_heap(x) }, }', 'struct Q { o: Option<HeapArray<u8>> }\n')),
    ('an Option of a product that owns', one('let t = S { data: b, used: usize(0) }; end(t)', S), one('match Option<S>::Some(S { data: b, used: usize(0) }) { None => { unit }, Some(t) => { end(t) }, }', S)),
    ('a parameter of a loop', one('loop (i = usize(0)) { if (i < usize(3)) { continue(i + usize(1)); } else { break unit; } }; release_heap(b)'),
     one('loop (i = usize(0), x = b) { if (i < usize(3)) { continue(i + usize(1), x); } else { release_heap(x); break unit; } }')),
    ('an owner used twice', one('let x = b; release_heap(x)'), one('let x = b; let y = b; release_heap(x)')),
    ('a result that is dropped', one('match try_heap_array<u8>(usize(2)) { None => { unit }, Some(x) => { release_heap(x) }, }; release_heap(b)'), one('try_heap_array<u8>(usize(2)); release_heap(b)')),
    ('an owner that is dropped', one('release_heap(b); unit'), one('b; unit')),
    ('the count is a usize', one('match try_heap_array<u32>(usize(2)) { None => { unit }, Some(x) => { release_heap(x) }, }; release_heap(b)'),
     one('match try_heap_array<u32>(u32(2)) { None => { unit }, Some(x) => { release_heap(x) }, }; release_heap(b)')),
    *[(f'elements of {t}', one('match try_heap_array<u8>(usize(2)) { None => { unit }, Some(x) => { release_heap(x) }, }; release_heap(b)', d),
       one(f'match try_heap_array<{t}>(usize(2)) {{ None => {{ unit }}, Some(x) => {{ release_heap(x) }}, }}; release_heap(b)', d))
      for t, d in (('ptr<u8>', ''), ('Option<u8>', ''), ('Option<ptr<u8>>', ''), ('HeapArray<u8>', ''), ('LifetimeDomain', ''), ('unit', ''), ('G', 'struct G { p: ptr<u8> }\n'))],
    ('a write through a read loan', one(f'loan_write(b) {{ |p| {idx} }}; release_heap(b)'), one(f'loan_read(b) {{ |p| {idx} }}; release_heap(b)')),
    ('release of a fixed array', one('let c = Array<u8,3>{u8(1), u8(2), u8(3)}; release_heap(b)'), one('let c = Array<u8,3>{u8(1), u8(2), u8(3)}; release_heap(b); release_heap(c)')),
]


def main():
    bad = shown = 0
    print('| rule | allowed twin | refused form |\n| --- | --- | --- |')
    for name, good, wrong in RULES:
        a, b = m9.measure(sys.argv[1], good, 'gcc-14'), m9.measure(sys.argv[1], wrong, 'gcc-14')
        runs, stops = a[:2] == ('NATIVE', 'ok'), a[0] is not None and b[0] == 'CHECK' and b[1] not in ('crash', 'internal')
        bad += b[0] != 'CHECK'
        shown += runs and stops
        print('|', name, '|', 'runs' if runs else ' '.join(map(str, a[:3])), '|', 'ACCEPTED' if b[0] != 'CHECK' else f'{b[1]} {b[2]}', '|')
    print(f'\n{len(RULES)} rules, shown {shown}, ACCEPTED {bad}')
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
