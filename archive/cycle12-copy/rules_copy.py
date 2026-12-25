#!/usr/bin/env python3
"""rules_copy.py NEWLANGC: what copy_elements takes (25.6a, #2517). The first program of a pair must run, the second must be refused by CHECK.
The expected results are read from the text of the specification, not from a compiler."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cycle9-next-set'))
import measure as m9  # noqa: E402
m9.ENV = {'ASAN_OPTIONS': 'allocator_may_return_null=1'}


def two(a, b, use='copy_elements(array_span(p), array_span(q))', pre='', ty=('u8', 'u8'), after='unit'):
    return f'{pre}fn main() -> unit {{ let a = Array<{ty[0]},2>{{{a}, {a}}}; let b = Array<{ty[1]},2>{{{b}, {b}}}; loan_write(a) {{ |p| loan_read(b) {{ |q| {use} }} }}; {after} }}\n'


ok = two('u8(1)', 'u8(2)', after='let z = loan_read(a) { |p| read(element(array_span(p), usize(1))) }; assert(z == u8(2)); unit')
S = 'struct S { a: u8, b: u8 }\nstruct T { a: u8, b: u8 }\n'
body = lambda t, x: f'fn f({t}) -> unit {{ {x} }}\nfn main() -> unit {{ unit }}\n'
RULES = [
    *[(f'{x} from {y}', two(f'{x}(1)', f'{x}(2)', ty=(x, x)), two(f'{x}(1)', f'{y}(2)', ty=(x, y))) for x, y in (('u8', 'm8'), ('u8', 'i8'), ('u16', 'u8'), ('usize', 'u64'), ('u32', 'usize'))],
    ('two products with the same fields', two('S { a: u8(1), b: u8(2) }', 'S { a: u8(3), b: u8(4) }', pre=S, ty=('S', 'S')), two('S { a: u8(1), b: u8(2) }', 'T { a: u8(3), b: u8(4) }', pre=S, ty=('S', 'T'))),
    ('a ref in place of a span', ok, two('u8(1)', 'u8(2)', 'copy_elements(p, q)')),
    ('a ref to an element', ok, two('u8(1)', 'u8(2)', 'copy_elements(element(array_span(p), usize(0)), element(array_span(q), usize(0)))')),
    ('the other order', ok, two('u8(1)', 'u8(2)', 'copy_elements(array_span(q), array_span(p))')),
    ('a count as well', ok, two('u8(1)', 'u8(2)', 'copy_elements(array_span(p), array_span(q), usize(2))')),
    ('one argument', ok, two('u8(1)', 'u8(2)', 'copy_elements(array_span(p))')),
    ('an Option of a span', body('d: span<write,u8>, s: Option<span<read,u8>>', 'match s { None => { unit }, Some(x) => { if (len(d) == len(x)) { copy_elements(d, x) } else { unit } }, }'), body('d: span<write,u8>, s: Option<span<read,u8>>', 'copy_elements(d, s)')),
    ('the result is a unit', ok, two('u8(1)', 'u8(2)', 'let n = copy_elements(array_span(p), array_span(q)); let m = n + usize(1); unit')),
    ('type arguments', ok, two('u8(1)', 'u8(2)', 'copy_elements<u8>(array_span(p), array_span(q))')),
    *[(f'elements of {t}', two('u8(1)', 'u8(2)', pre=d), two(v, v, pre=d, ty=(t, t))) for t, v, d in (('Option<u8>', 'Option<u8>::Some(u8(1))', ''), ('E', 'E::A', 'sum E { A, B }\n'))],
    ('elements that own', body('d: span<write,u8>, s: span<read,u8>', 'if (len(d) == len(s)) { copy_elements(d, s) } else { unit }'), body('d: span<write,HeapArray<u8>>, s: span<read,HeapArray<u8>>', 'if (len(d) == len(s)) { copy_elements(d, s) } else { unit }')),
    ('elements with a ptr', S + body('d: span<write,S>, s: span<read,S>', 'if (len(d) == len(s)) { copy_elements(d, s) } else { unit }'), 'struct S { a: ptr<u8> }\n' + body('d: span<write,S>, s: span<read,S>', 'if (len(d) == len(s)) { copy_elements(d, s) } else { unit }')),
]
FREE = [('the source may be a write span', two('u8(1)', 'u8(2)', 'let d = array_span(p); copy_elements(d, d)')),
        ('a function of that name comes first', 'fn copy_elements(a: usize) -> usize { a }\nfn main() -> unit { let x = copy_elements(usize(3)); assert(x == usize(3)); unit }\n'),
        ('a local of that name', 'fn main() -> unit { let copy_elements = usize(3); assert(copy_elements == usize(3)); unit }\n')]


def main():
    bad = shown = 0
    print('| rule | allowed | refused form |\n| --- | --- | --- |')
    for name, good, wrong in RULES:
        a, b = m9.measure(sys.argv[1], good, 'gcc-14'), m9.measure(sys.argv[1], wrong, 'gcc-14')
        runs, stops = a[:2] == ('NATIVE', 'ok'), b[0] == 'CHECK' and b[1] not in ('crash', 'internal')
        bad += not stops
        shown += runs and stops
        print('|', name, '|', 'runs' if runs else ' '.join(map(str, a[:3])), '|', f'{b[1]} {b[2]}' if stops else 'ACCEPTED OR CRASHED', '|')
    n = 0
    for name, s in FREE:
        a = m9.measure(sys.argv[1], s, 'gcc-14')
        n += a[:2] == ('NATIVE', 'ok')
        print('|', name, '|', 'runs' if a[:2] == ('NATIVE', 'ok') else ' '.join(map(str, a[:3])), '| |')
    print(f'\n{len(RULES)} pairs, shown {shown}, ACCEPTED or crashed {bad}; {len(FREE)} allowed forms, run {n}')
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
