#!/usr/bin/env python3
"""rules_entry.py --make 'COMMAND': which declarations and bodies may be exported (#2517, 1). COMMAND is the one of run_entry.py.

The first program of a pair must give a library, the second must be refused. The expected results are read from the text of the entry (31.1), not from a compiler.
Then: the names that the library shows, the declarations of its header, and every value type passed in and out at its limits."""
import re
import subprocess
import sys
import tempfile
from model import CTYPE, SIZE
F = 'export(c) fn f({}) -> {} {{ {} }}\n'
fn = lambda p, r='usize', b='usize(0)': F.format(p, r, b)
ok = fn('x: usize')
at0 = 'if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(0) }'
S = 'struct S { a: u8, b: u8 }\n'
R = [
    # what a parameter may be
    *[(f'{t} without nonnull', fn(f'nonnull r: {t}'), fn(f'r: {t}')) for t in ('ref<read,u8>', 'ref<write,u32>', 'ref<read,Array<u8,4>>', 'ref<write,Array<u16,2>>', 'span<read,u8>', 'span<write,u64>')],
    ('cstr span without nonnull', fn('nonnull cstr s: span<read,u8>'), fn('cstr s: span<read,u8>')),
    *[(f'nonnull on {t}', fn(f'x: {t}'), fn(f'nonnull x: {t}')) for t in ('u8', 'bool', 'Option<u8>', 'Option<span<read,u8>>', 'Option<span<write,u8>>')],
    ('nonnull on an Option string', fn('cstr s: Option<span<read,u8>>'), fn('nonnull cstr s: Option<span<read,u8>>')),
    *[(f'cstr on {t}', fn(f'cstr s: Option<span<read,u8>>'), fn(f'cstr s: {t}')) for t in ('Option<span<write,u8>>', 'Option<span<read,m8>>', 'Option<span<read,byte>>', 'Option<span<read,i8>>', 'Option<span<read,u16>>', 'Option<u8>', 'u8')],
    ('cstr on a ref', fn('nonnull cstr s: span<read,u8>'), fn('nonnull cstr s: ref<read,u8>')),
    ('cstr on a writable span', fn('nonnull cstr s: span<read,u8>'), fn('nonnull cstr s: span<write,u8>')),
    ('the order of the two marks', fn('nonnull cstr s: span<read,u8>'), fn('cstr nonnull s: span<read,u8>')),
    ('a mark twice', fn('nonnull s: span<read,u8>'), fn('nonnull nonnull s: span<read,u8>')),
    *[(f'an Option of {t}', fn('x: Option<u8>'), fn(f'x: Option<{t}>')) for t in ('ref<read,u8>', 'ref<write,u8>', 'ref<read,Array<u8,4>>')],
    ('a product', S + fn('x: u8'), S + fn('x: S')),
    ('a span of products', S + fn('nonnull s: span<read,u8>'), S + fn('nonnull s: span<read,S>')),
    ('a ref to a product', S + fn('nonnull r: ref<read,u8>'), S + fn('nonnull r: ref<read,S>')),
    ('an Array as a value', fn('nonnull r: ref<read,Array<u8,4>>'), fn('x: Array<u8,4>')),
    ('an Array of 0', fn('nonnull r: ref<read,Array<u8,1>>'), fn('nonnull r: ref<read,Array<u8,0>>')),
    ('an Array of Arrays', fn('nonnull r: ref<read,Array<u8,4>>'), fn('nonnull r: ref<read,Array<Array<u8,2>,2>>')),
    ('a span of Arrays', fn('nonnull s: span<read,u8>'), fn('nonnull s: span<read,Array<u8,2>>')),
    ('a HeapArray', fn('x: u8'), fn('x: HeapArray<u8>', b='release_heap(x); usize(0)')),
    ('a ptr', fn('x: u8'), fn('x: ptr<u8>')),
    ('unit as a parameter', fn('x: u8'), fn('x: unit')),
    # what a result may be
    *[(f'a result of {t}', p + fn('x: u8', 'u8', 'x'), p + fn('x: u8', t, b)) for t, b, p in (('Option<u8>', 'Option<u8>::Some(x)', ''), ('S', 'S { a: x, b: x }', S), ('Array<u8,2>', 'Array<u8,2>{x, x}', ''))],
    ('a span as a result', fn('nonnull s: span<read,u8>', 'u8', at0), fn('nonnull s: span<read,u8>', 'span<read,u8>', 's')),
    # the declaration
    ('generic', ok, 'export(c) fn f<T>(x: usize) -> usize { x }\n'),
    ('another language', ok, ok.replace('(c)', '(rust)')),
    ('no language', ok, ok.replace('(c)', '')),
    ('export of a struct', S + ok, 'export(c) ' + S + ok),
    ('marks without export', ok + 'fn g(s: span<read,u8>) -> usize { len(s) }\n', ok + 'fn g(nonnull s: span<read,u8>) -> usize { len(s) }\n'),
    ('no exported function at all', ok, 'fn f(x: usize) -> usize { x }\n'),
    # names
    *[(f'the function name {n}', ok, ok.replace('fn f(', f'fn {n}(')) for n in ('main', 'int', 'while', 'restrict', 'inline', 'register', 'auto', 'typedef', 'nullptr', 'constexpr', 'typeof', 'alignas', 'thread_local', 'static_assert', '_x', '_Bool', '__f', 'nl_', 'nl_scan',
                                                                                 'malloc', 'free', 'printf', 'strlen', 'memcpy', 'abs', 'time', 'errno', 'stdout', 'size_t', 'uint8_t', 'FILE', 'div_t', 'NULL', 'EOF', 'INT_MAX', 'isnan', 'sin', 'sinf', 'offsetof', 'va_arg', 'setjmp', 'signal', 'thrd_create', 'atomic_load', 'cexp', 'wcslen')],
    *[(f'the parameter name {n}', ok, fn(f'{n}: usize')) for n in ('int', 'restrict', 'default', 'volatile', 'nullptr', 'typeof', 'NULL', 'EOF', 'INT_MAX', 'errno', 'assert', 'I', 'stdin')],
    ('a name with _len twice', fn('nonnull s: span<read,u8>, s_len2: usize'), fn('nonnull s: span<read,u8>, s_len: usize')),
    ('a name with _len twice, the other order', fn('n_len2: usize, n: Option<span<read,u8>>'), fn('n_len: usize, n: Option<span<read,u8>>')),
    # the body is checked for every call that the checks let through
    ('an index that nothing checks', fn('nonnull s: span<read,u8>', 'u8', at0), fn('nonnull s: span<read,u8>', 'u8', 'read(element(s, usize(0)))')),
    ('an index that only a caller in Pank keeps', fn('nonnull s: span<read,u8>, i: usize', 'u8', 'if (i < len(s)) { read(element(s, i)) } else { u8(0) }') + 'fn g() -> u8 { let a = Array<u8,3>{u8(1), u8(2), u8(3)}; loan_read(a) { |r| f(array_span(r), usize(2)) } }\n',
     fn('nonnull s: span<read,u8>, i: usize', 'u8', 'read(element(s, i))') + 'fn g() -> u8 { let a = Array<u8,3>{u8(1), u8(2), u8(3)}; loan_read(a) { |r| f(array_span(r), usize(2)) } }\n'),
    ('two lengths taken as equal', fn('nonnull s: span<read,u8>, nonnull t: span<read,u8>, i: usize', 'u8', 'if (i < len(s) && i < len(t)) { read(element(t, i)) } else { u8(0) }'), fn('nonnull s: span<read,u8>, nonnull t: span<read,u8>, i: usize', 'u8', 'if (i < len(s)) { read(element(t, i)) } else { u8(0) }')),
    ('the string has no 0', fn('nonnull cstr s: span<read,u8>', 'u8', 'if (usize(0) < len(s)) { let e = read(element(s, usize(0))); if (e > u8(0)) { u8(200) / e } else { u8(0) } } else { u8(0) }'), fn('nonnull cstr s: span<read,u8>', 'u8', 'if (usize(0) < len(s)) { let e = read(element(s, usize(0))); u8(200) / e } else { u8(0) }')),
    ('a string is not empty', fn('nonnull cstr s: span<read,u8>', 'u8', at0), fn('nonnull cstr s: span<read,u8>', 'u8', 'read(element(s, usize(0)))')),
    ('a value added without a check', fn('x: u8', 'u8', 'if (x < u8(200)) { x + u8(1) } else { x }'), fn('x: u8', 'u8', 'x + u8(1)')),
    ('an index past an Array', fn('nonnull r: ref<read,Array<u8,4>>', 'u8', 'let s = array_span(r); read(element(s, usize(3)))'), fn('nonnull r: ref<read,Array<u8,4>>', 'u8', 'let s = array_span(r); read(element(s, usize(4)))')),
    # two spans of one type may overlap, so a write to one changes what was read from the other
    ('a value read again after a write to the other span', fn('nonnull s: span<read,usize>, nonnull t: span<write,usize>', 'usize', 'if (usize(0) < len(s) && usize(0) < len(t)) { let i = read(element(s, usize(0))); if (i < len(s)) { store(element(t, usize(0)), usize(9)); read(element(s, i)) } else { usize(0) } } else { usize(0) }'),
     fn('nonnull s: span<read,usize>, nonnull t: span<write,usize>', 'usize', 'if (usize(0) < len(s) && usize(0) < len(t)) { if (read(element(s, usize(0))) < len(s)) { store(element(t, usize(0)), usize(9)); read(element(s, read(element(s, usize(0))))) } else { usize(0) } } else { usize(0) }')),
    # what was lent must not stay
    ('a ref that is kept', fn('nonnull r: ref<read,u8>', 'u8', 'read(r)'), fn('nonnull r: ref<read,u8>', 'ref<read,u8>', 'r')),
    ('a write through a read ref', fn('nonnull r: ref<write,u8>', 'unit', 'store(r, u8(1))'), fn('nonnull r: ref<read,u8>', 'unit', 'store(r, u8(1))')),
    ('an Option used as if it were Some', fn('x: Option<u8>', 'u8', 'match x { None => { u8(0) }, Some(v) => { v }, }'), fn('x: Option<u8>', 'u8', 'x')),
]
# words that keep their meaning as names
FREE = [('export, nonnull and cstr are ordinary names', 'fn export(nonnull: usize, cstr: usize) -> usize { let c = nonnull; if (c < cstr) { cstr } else { c } }\n' + fn('nonnull: usize, cstr: usize', b='export(nonnull, cstr)')),
        ('nonnull nonnull: a mark and a name', fn('nonnull nonnull: span<read,u8>', b='len(nonnull)')),
        ('cstr cstr: a mark and a name', fn('cstr cstr: Option<span<read,u8>>')),
        ('ref<mode,V> in a plain function', 'fn g(r: ref<write,u8>, a: ref<read,Array<u8,3>>) -> unit { let s = array_span(a); store(r, read(element(s, usize(1)))) }\n' + fn('nonnull r: ref<write,u8>, nonnull a: ref<read,Array<u8,3>>', 'unit', 'g(r, a)')),
        ('a call inside Pank has no checks at the entry', fn('nonnull s: span<read,u8>, nonnull t: span<write,u8>', b='len(s)') + 'fn g() -> usize { let a = Array<u8,3>{u8(1), u8(2), u8(3)}; loan_write(a) { |r| let s = array_span(r); f(s, s) } }\n'),
        ('main is an ordinary function', ok + 'fn main() -> unit { unit }\n')]
INT = [t for t in SIZE if t not in ('bool', 'byte')]
VALUES = ''.join(f'export(c) fn id_{t}(x: {t}) -> {t} {{ x }}\nexport(c) fn or_{t}(x: Option<{t}>, d: {t}) -> {t} {{ match x {{ None => {{ d }}, Some(v) => {{ v }}, }} }}\n'
                 f'export(c) fn put_{t}(nonnull r: ref<write,{t}>, x: {t}) -> unit {{ store(r, x) }}\nexport(c) fn last_{t}(nonnull r: ref<read,Array<{t},3>>) -> {t} {{ let s = array_span(r); read(element(s, usize(2))) }}\n' for t in SIZE) + 'fn main() -> unit { unit }\nfn hidden(x: u8) -> u8 { x }\n'


def test_values():
    o = ['#include "lib.h"', '#include <string.h>', '#include <stdio.h>', 'int main(void) { int bad = 0;']
    for t, size in SIZE.items():
        c, bits = CTYPE[t], 8 * size
        L = ['0', '1'] if t == 'bool' else ['0', '1', *((f'INT{bits}_MIN', f'INT{bits}_MAX', '-1') if t[0] == 'i' else (f'UINT{bits}_MAX', f'(UINT{bits}_MAX >> 1) + 1'))]
        for v in L:
            o.append(f'{{ {c} v = ({c}){v}, d = ({c})1, w = ({c})!v, a[3] = {{d, d, v}}; put_{t}(&w, v); if (id_{t}(v) != v || or_{t}(&v, d) != v || or_{t}(0, v) != v || w != v || last_{t}(a) != v || a[0] != d) {{ bad++; puts("{t} {v}"); }} }}')
    return '\n'.join(o) + '\nreturn bad; }\n'


def lib(command, source, d):
    open(d + '/lib.nl', 'w').write(source)
    q = subprocess.run(command.format(src=d + '/lib.nl', c=d + '/lib.c', h=d + '/lib.h'), shell=True, capture_output=True, text=True, cwd=d)
    return q.returncode, (re.search(r'error\((\w+)\)\[([^]]+)\]', q.stderr) or [q.stderr[:80]])[0]


def main():
    command = sys.argv[2]
    bad = shown = 0
    with tempfile.TemporaryDirectory() as d:
        print('| rule | allowed | refused form |\n| --- | --- | --- |')
        for name, good, wrong in R:
            (a, x), (b, y) = lib(command, good, d), lib(command, wrong, d)
            strange = b < 0 or 'internal' in y.lower()
            bad += not b or strange
            shown += not a and b > 0 and not strange
            print('|', name, '|', 'builds' if not a else x, '|', 'ACCEPTED' if not b else y, '|')
        n = 0
        for name, s in FREE:
            a, x = lib(command, s, d)
            n += not a
            print('|', name, '|', 'builds' if not a else x, '| |')
        print(f'\n{len(R)} pairs, shown {shown}, ACCEPTED or crashed {bad}; {len(FREE)} allowed forms, built {n}\n')
        a, x = lib(command, VALUES, d)
        if a:
            print('values: not built:', x)
        else:
            open(d + '/t.c', 'w').write(test_values())
            for cc in (['gcc-14', '-O2'], ['clang', '-O2'], ['gcc-14', '-O1', '-fsanitize=address,undefined', '-fno-sanitize-recover=all']):
                g = subprocess.run([*cc, '-std=c17', '-Wall', '-Wextra', 't.c', 'lib.c', '-o', 'x'], capture_output=True, text=True, cwd=d)
                q = g.returncode or subprocess.run([d + '/x'], capture_output=True, text=True)
                print('values,', ' '.join(cc[:2]) + ':', g.stderr[:300] if g.returncode else 'right' if q.returncode == 0 else 'WRONG ' + q.stdout[:200] + q.stderr[:200])
                bad += bool(g.returncode) or q.returncode != 0
            subprocess.run(['gcc-14', '-std=c17', '-O2', '-c', 'lib.c', '-o', 'lib.o'], cwd=d, check=True)
            names = {x.split()[-1] for x in subprocess.run(['nm', '-g', '--defined-only', 'lib.o'], cwd=d, capture_output=True, text=True, check=True).stdout.splitlines()}
            want = {f'{p}_{t}' for p in ('id', 'or', 'put', 'last') for t in SIZE}
            print('names that the library shows:', 'right' if names == want else f'WRONG: more {sorted(names - want)[:9]}, missing {sorted(want - names)[:9]}')
            bad += names != want
            twice = [lib(command, VALUES, d), open(d + '/lib.c').read() + open(d + '/lib.h').read()][1] == [lib(command, VALUES, d), open(d + '/lib.c').read() + open(d + '/lib.h').read()][1]
            print('the same input gives the same files:', twice)
            bad += not twice
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
