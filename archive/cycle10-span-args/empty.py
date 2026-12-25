#!/usr/bin/env python3
"""empty.py NEWLANGC: spans of Array<T,0>, given to functions in every way (#2503, after PR 2505 repaired one of them).

Each input is checked, compiled with -O2 and with ASan/UBSan, and run. The twin reads element 0 without looking at the length and must be refused."""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cycle9-scale'))
from scale import check, native  # noqa: E402

LIT = {'u8': 'u8({})', 'usize': 'usize({})', 'bool': 'true', 'P': 'P {{ i: usize({}), n: u8(1) }}'}


def make(E, lend, par, way, part, bad):
    opt = way == 'option'
    T = f'Option<span<{par},{E}>>' if opt else f'span<{par},{E}>'
    look = 'let e = read(element(w, usize(0))); usize(1)'
    body = look if bad else f'if (len(w) == usize(0)) {{ usize(7) }} else {{ {look} }}'
    f = f'fn f(v: {T}) -> usize {{ ' + (f'match v {{ None => {{ usize(9) }}, Some(w) => {{ {body} }}, }}' if opt else 'let w = v; ' + body) + ' }\n'
    if way == 'chain':
        f += f'fn g(v: {T}) -> usize {{ f(v) }}\n'
    a = {'whole': 'array_span(r)', 'part': 'subspan(array_span(r), usize(0), usize(0))'}[part]
    a = f'{T}::Some({a})' if opt else a
    call = 'g' if way == 'chain' else 'f'
    return (('struct P { i: usize, n: u8 }\n' if E == 'P' else '') + f + f'fn main() -> unit {{\n let a = Array<{E},0>{{}};\n let b = Array<{E},2>{{{LIT[E].format(1)}, {LIT[E].format(2)}}};\n'
            f' let x = loan_{lend}(a) {{ |r| {call}({a}) }};\n' + ('' if bad else ' assert(x == usize(7));\n') + f' let y = loan_{lend}(b) {{ |r| {call}({a.replace("usize(0), usize(0)", "usize(0), usize(2)")}) }};\n' + ('' if bad else ' assert(y == usize(1));\n') + ' unit\n}\n')


n = wrong = 0
for E, (lend, par), way, part in itertools.product(LIT, (('read', 'read'), ('write', 'write'), ('write', 'read')), ('function', 'chain', 'option'), ('whole', 'part')):
    if way == 'option' and lend != par:
        continue  # §25.8 gives no weakening inside an Option
    s = make(E, lend, par, way, part, False)
    ok, code, _ = check(sys.argv[1], s)
    run = native(sys.argv[1], s, 'gcc-14') if ok else code
    bad, why, _ = check(sys.argv[1], make(E, lend, par, way, part, True))
    n += 1
    if run != 'ok' or bad:
        wrong += 1
        print(E, lend, par, way, part, '| safe:', run, '| twin:', 'ACCEPTED' if bad else why)
print(n, 'pairs,', n - wrong, 'as expected')
sys.exit(wrong > 0)
