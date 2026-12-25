#!/usr/bin/env python3
"""Axes added in cycle 10 (#2503 3): calls that pass a span, and arrays of up to 1,024 elements. The older axes: ../cycle9-scale/scale.py.

  scale10.py NEWLANGC OUT.tsv [--only NAME[,NAME]] [--native GCC]     --write DIR N[,N...]

  call/span-*     n calls; the parameter is a span (§25.11). call/ref-* is the same program with a borrowed Array: read the two together
  element/*       one function over an array of n elements; *-span takes spans, *-ref borrowed Arrays
Every input is valid. *_bad has one mistake (one element too far) and must be refused at every size.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cycle9-scale'))
from scale import check, native  # noqa: E402

CALLS, ELEMENTS = (1, 2, 4, 8, 16, 32, 64, 128, 192, 256), (16, 64, 256, 512, 1024)


def arr(n, k=3):
    return f'Array<u8,{n}>{{' + ', '.join(f'u8({i % k})' for i in range(n)) + '}'


def call(kind, op, bad=False):
    """each call reads or writes element 1 behind a length check; the caller looks at the array at the end"""
    lt = '<=' if bad else '<'
    if op == 'read':
        body, ret = f'if (usize(1) {lt} len(v)) {{ read(element(v, usize(1))) }} else {{ u8(9) }}', 'u8'
    else:
        body, ret = f'if (usize(1) {lt} len(v)) {{ store(element(v, usize(1)), u8(7)) }} else {{ unit }}', 'unit'
    if op == 'overlap':
        body, ret = f'if (usize(1) {lt} len(v)) {{ store(element(v, usize(1)), u8(7)) }} else {{ unit }}; if (usize(0) < len(w)) {{ read(element(w, usize(0))) }} else {{ u8(9) }}', 'u8'
    m = 'read' if op == 'read' else 'write'
    n_ = 1 if bad else 4

    def make(n):
        A = f'ref<{m},Array<u8,{n_}>>'
        S = f'span<{m},u8>'
        one = 'f(array_span(r))'
        if kind == 'ref':
            head = f'fn f(a: {A}) -> {ret} {{ let v = array_span(a); {body} }}\n'
            one = 'f(r)'
        elif op == 'overlap':
            head = f'fn f(v: {S}, w: span<read,u8>) -> {ret} {{ {body} }}\n'
            one = 'let s = array_span(r); f(s, ' + ('s' if bad else 'subspan(s, usize(1), usize(2))') + ')'
        elif kind == 'mid':
            head = f'fn g(v: {S}) -> {ret} {{ {body} }}\nfn f(v: {S}) -> {ret} {{ g(v) }}\n'
        elif kind == 'option':
            head = f'fn f(o: Option<{S}>) -> {ret} {{ match o {{ None => {{ {"u8(9)" if ret == "u8" else "unit"} }}, Some(v) => {{ {body} }}, }} }}\n'
            one = f'f(Option<{S}>::Some(array_span(r)))'
        else:
            head = f'fn f(v: {S}) -> {ret} {{ {body} }}\n'
        want = {'read': 'u8(1)', 'overlap': 'u8(7)'}.get(op)
        calls = ''.join(f' let x{i} = loan_{m}(a) {{ |r| {one} }};\n' + (f' assert(x{i} == {want});\n' if want and not bad else '') for i in range(n))
        return head + f'fn main() -> unit {{\n let a = {arr(n_)};\n{calls} unit }}\n'
    return make


def element(form, op, bad=False):
    def make(n):
        lt = '<=' if bad else '<'
        P = lambda m: f'span<{m},u8>' if form == 'span' else f'ref<{m},Array<u8,{n}>>'
        arg = (lambda r: f'array_span({r})') if form == 'span' else (lambda r: r)
        pre = lambda *names: '' if form == 'span' else ''.join(f'let {x} = array_span({x}0); ' for x in names)
        q = lambda x: x if form == 'span' else x + '0'
        see = lambda v: f' let y = loan_read(a) {{ |r| read(element(array_span(r), usize({n - 1}))) }};\n assert(y == u8({v}));\n unit }}\n'
        if op == 'read':
            return (f'fn f({q("v")}: {P("read")}, i: usize) -> u8 {{ {pre("v")}if (i {lt} len(v)) {{ read(element(v, i)) }} else {{ u8(9) }} }}\n'
                    f'fn main() -> unit {{\n let a = {arr(n)};\n let x = loan_read(a) {{ |r| f({arg("r")}, usize({n - 1})) }};\n assert(x == u8({(n - 1) % 3}));\n let z = loan_read(a) {{ |r| f({arg("r")}, usize({n})) }};\n assert(z == u8(9));\n unit }}\n')
        if op == 'write':
            return (f'fn f({q("v")}: {P("write")}) -> unit {{ {pre("v")}loop (i = usize(0)) {{ if (i {lt} len(v)) {{ store(element(v, i), u8(5)); continue(i + usize(1)); }} else {{ break unit; }} }} }}\n'
                    f'fn main() -> unit {{\n let a = {arr(n)};\n loan_write(a) {{ |r| f({arg("r")}) }};\n' + see(5))
        return (f'fn f({q("d")}: {P("write")}, {q("v")}: {P("read")}) -> unit {{ {pre("d", "v")}loop (i = usize(0)) {{ if (i < len(v)) {{ if (i {lt} len(d)) {{ store(element(d, i), read(element(v, i))); continue(i + usize(1)); }} else {{ break unit; }} }} else {{ break unit; }} }} }}\n'
                .replace('i < len(v)', 'i <= len(v)' if bad else 'i < len(v)')
                + f'fn main() -> unit {{\n let a = {arr(n, 1)};\n let b = {arr(n)};\n loan_write(a) {{ |w| loan_read(b) {{ |r| f({arg("w")}, {arg("r")}) }} }};\n' + see((n - 1) % 3))
    return make


AXES = {f'call/{k}-{o}': (call(k, o), call(k, o, True), CALLS) for k, o in
        (('ref', 'read'), ('span', 'read'), ('mid', 'read'), ('option', 'read'), ('ref', 'write'), ('span', 'write'), ('mid', 'write'), ('option', 'write'), ('span', 'overlap'))}
AXES.update({f'element/{o}-{f}': (element(f, o), element(f, o, True), ELEMENTS) for o in ('read', 'write', 'copy') for f in ('ref', 'span')})


def main():
    a = sys.argv[1:]
    opt = lambda k: a[a.index(k) + 1] if k in a else ''
    if a[0] == '--write':
        os.makedirs(a[1], exist_ok=True)
        for name, (make, bad, _) in AXES.items():
            for n in map(int, a[2].split(',')):
                open(f'{a[1]}/{name.replace("/", "-")}-{n:04}.nl', 'w').write(make(n))
                open(f'{a[1]}/{name.replace("/", "-")}-{n:04}-bad.nl', 'w').write(bad(n))
        return
    print('| axis | ' + 'result and CHECK ms at each n | twin with a mistake | native at the largest accepted n |\n| --- | --- | --- | --- |')
    with open(a[1], 'w') as out:
        print('axis', 'n', 'chars', 'result', 'diagnostic', 'check_ms', 'twin', 'twin_diagnostic', sep='\t', file=out)
        for name, (make, bad, sizes) in AXES.items():
            if opt('--only') and not any(name.startswith(o) for o in opt('--only').split(',')):
                continue
            cells, accepted, last = [], [], 0
            for n in sizes:
                s = make(n)
                ok, code, ms = check(a[0], s, 3)
                twin, why, _ = check(a[0], bad(n))
                accepted += [n] if twin else []
                last = n if ok else last
                cells.append(f'{n}: {ms:.0f}' if ok else f'{n}: {code}')
                print(name, n, len(s), 'accept' if ok else 'refuse', code, f'{ms:.1f}', 'ACCEPT' if twin else 'refuse', why, sep='\t', file=out)
                if not ok and len(cells) > 1 and cells[-1].split(': ')[1] == cells[-2].split(': ')[-1]:
                    break  # the same refusal twice: larger sizes say nothing new
            print(f'| {name} | {", ".join(cells)} | {f"ACCEPTED at {accepted}" if accepted else "refused"} | {native(a[0], make(last), opt("--native")) if opt("--native") and last else ""} |', flush=True)


if __name__ == '__main__':
    main()
