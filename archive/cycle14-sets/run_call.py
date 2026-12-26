#!/usr/bin/env python3
"""run_call.py --make 'COMMAND' [--cc gcc-14,clang]: libraries of Pank that call C, built and run (#2535, #2531).

COMMAND writes the C files of one unit into a directory, with {src} the unit, {dir} the directory, {h} the header of the product (lib.h).
The harness compiles every .c of the directory with the C side below, at -O0, -O2 and with ASan and UBSan, and compares what the driver prints.
A 'trap' run must print the lines before the call and then stop; a 'mismatch' unit must not compile. Answers are written by hand from section 31.2 of the draft."""
import glob
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
H = '#ifndef LIB_H\n#define LIB_H\n#include <stddef.h>\n#include <stdint.h>\n#include <stdbool.h>\n'
U = 'unchecked extern(c) fn '
O = 'extern(c) type Obj;\n'
SP = 'export(c) fn f(nonnull s: span<write,u8>, nonnull t: span<write,u8>) -> usize '
OBJ = 'typedef struct Obj Obj; struct Obj { int n; unsigned char b[8]; };\n'
D = '#include "lib.h"\n#include "%s"\n#include <stdio.h>\nint main(void) { setvbuf(stdout, 0, _IONBF, 0);\n'
# name, unit, header, C side, driver, output, kind
R = []


def run(name, unit, head, side, drive, out, kind='run'): R.append((name, unit, head, side, drive, out, kind))


for t, c, v, w in (('u8', 'uint8_t', '255', '255'), ('u16', 'uint16_t', '65535', '65535'), ('u32', 'uint32_t', '4294967295u', '4294967295'), ('u64', 'uint64_t', '18446744073709551615u', '18446744073709551615'),
                   ('i8', 'int8_t', '-128', '-128'), ('i16', 'int16_t', '-32768', '-32768'), ('i32', 'int32_t', '(-2147483647-1)', '-2147483648'), ('i64', 'int64_t', '(-9223372036854775807-1)', '-9223372036854775808'),
                   ('usize', 'size_t', 'SIZE_MAX', '18446744073709551615')):
    sg = t[0] == 'i'
    p = ('%lld', '(long long)') if sg else ('%llu', '(unsigned long long)')
    run(f'value {t}', f'{U}c1(x: {t}, y: {t}) -> {t};\nexport(c) fn f(x: {t}, y: {t}) -> {t} {{ c1(y, x) }}\n', f'{c} c1({c} x, {c} y);\n', f'{c} c1({c} x, {c} y) {{ printf("{p[0]} {p[0]}\\n", {p[1]}x, {p[1]}y); return x; }}\n',
        f' printf("{p[0]}\\n", {p[1]}f(1, {v}));\n', f'{w} 1\n{w}\n')
run('value bool', U + 'c1(x: bool) -> bool;\nexport(c) fn f(x: bool) -> u8 { if (c1(x)) { u8(5) } else { u8(6) } }\n', 'bool c1(bool x);\n', 'bool c1(bool x) { return !x; }\n', ' printf("%d %d\\n", f(true), f(false));\n', '6 5\n')
run('order and number of calls', U + 'c1(x: usize) -> usize;\n' + U + 'c2(x: usize, y: usize) -> unit;\nexport(c) fn f(x: usize) -> unit {\n c1(x);\n c1(x);\n c2(c1(usize(3)), c1(usize(4)));\n let k = c1(usize(5));\n unit }\n',
    'size_t c1(size_t x);\nvoid c2(size_t x, size_t y);\n', 'size_t c1(size_t x) { printf("%zu ", x); return x + 10; }\nvoid c2(size_t x, size_t y) { printf("(%zu %zu) ", x, y); }\n', ' f(9); puts("");\n', '9 9 3 4 (13 14) 5 \n')
run('two answers of one call', U + 'c1(x: usize) -> usize;\nexport(c) fn f(x: usize) -> bool { let a = c1(x);\n let b = c1(x);\n a == b }\n', 'size_t c1(size_t x);\n', 'static size_t n; size_t c1(size_t x) { return x + n++; }\n', ' printf("%d\\n", f(1));\n', '0\n')
run('only the arm that runs', U + 'c1(x: usize) -> usize;\nexport(c) fn f(x: usize) -> usize { if (x < usize(5)) { c1(x) } else { usize(7) } }\n', 'size_t c1(size_t x);\n', 'size_t c1(size_t x) { printf("called "); return x; }\n', ' printf("%zu\\n", f(4)); printf("%zu\\n", f(5));\n', 'called 4\n7\n')
run('written range is read again', U + 'c1(s: span<write,u8>) -> usize;\nexport(c) fn f(nonnull s: span<write,u8>) -> u8 { let k = c1(s);\n if (k < len(s)) { read(element(s, k)) } else { u8(0) } }\n', 'size_t c1(uint8_t *s, size_t n);\n',
    'size_t c1(uint8_t *s, size_t n) { for (size_t i = 0; i < n; i++) s[i] = (uint8_t)(40 + i); return 2; }\n', ' uint8_t a[4] = {1, 2, 3, 4}; printf("%d\\n", f(a, 4)); printf("%d\\n", a[3]);\n', '42\n43\n')
run('a local is written', U + 'c1(r: ref<write,usize>) -> unit;\nexport(c) fn f(x: usize) -> usize { let m = x;\n loan_write(m) { |r| c1(r) };\n m }\n', 'void c1(size_t *r);\n', 'void c1(size_t *r) { *r *= 3; }\n', ' printf("%zu\\n", f(7));\n', '21\n')
run('a fixed array', U + 'c1(r: ref<write,Array<u16,3>>) -> unit;\nexport(c) fn f(x: u16) -> u16 { let a = Array<u16,3>{x, x, x};\n loan_write(a) { |r| c1(r) };\n loan_read(a) { |r| read(element(array_span(r), usize(2))) } }\n', 'void c1(uint16_t *r);\n',
    'void c1(uint16_t *r) { r[2] = (uint16_t)(r[0] + 5); }\n', ' printf("%d\\n", f(7));\n', '12\n')
for t, c in (('u8', 'uint8_t'), ('u32', 'uint32_t'), ('u64', 'uint64_t')):
    run(f'empty range {t}', f'{U}c1(s: span<read,{t}>, z: Option<span<read,{t}>>) -> usize;\nexport(c) fn f(nonnull s: span<read,{t}>, n: usize) -> usize {{ if (n <= len(s)) {{ c1(subspan(s, n, usize(0)), Option<span<read,{t}>>::None) }} else {{ usize(9) }} }}\n',
        f'size_t c1(const {c} *s, size_t n, const {c} *z, size_t k);\n', f'size_t c1(const {c} *s, size_t n, const {c} *z, size_t k) {{ printf("%d %d %zu %d %zu\\n", s != 0, (int)((uintptr_t)s % _Alignof({c})), n, z == 0, k); return 1; }}\n',
        f' {c} a[3] = {{0}}; f(a, 3, 0); f(a, 3, 3); f(a, 0, 0);\n', '1 0 0 1 0\n' * 3)
run('Some of an empty range', U + 'c1(z: Option<span<read,u8>>) -> usize;\nexport(c) fn f(nonnull s: span<read,u8>) -> usize { c1(Option<span<read,u8>>::Some(s)) }\n', 'size_t c1(const uint8_t *z, size_t k);\n', 'size_t c1(const uint8_t *z, size_t k) { printf("%d ", z != 0); return k; }\n',
    ' uint8_t a[3] = {0}; printf("%zu\\n", f(a, 3)); printf("%zu\\n", f(a, 0));\n', '1 3\n1 0\n')
run('an empty HeapArray', U + 'c1(s: span<write,u32>) -> usize;\nexport(c) fn f(n: usize) -> usize { match try_heap_array<u32>(n) { None => { usize(9) }, Some(h) => { let k = loan_write(h) { |r| c1(array_span(r)) };\n release_heap(h);\n k }, } }\n', 'size_t c1(uint32_t *s, size_t n);\n',
    'size_t c1(uint32_t *s, size_t n) { size_t z = 0; for (size_t i = 0; i < n; i++) z += s[i]; printf("%d %d %zu ", s != 0, (int)((uintptr_t)s % 4), z); return n; }\n', ' printf("%zu\\n", f(0)); printf("%zu\\n", f(5));\n', '1 0 0 0\n1 0 0 5\n')
run('an object passes through', O + U + 'c1(l: ref<write,Obj>, s: span<read,u8>) -> i32;\n' + U + 'c2(l: ref<read,Obj>) -> i32;\nfn g(l: ref<read,Obj>) -> i32 { c2(l) }\nexport(c) fn f(nonnull l: ref<write,Obj>, nonnull s: span<read,u8>) -> i32 { let a = c1(l, s);\n g(l) }\n',
    OBJ + 'int32_t c1(Obj *l, const uint8_t *s, size_t n);\nint32_t c2(const Obj *l);\n', 'int32_t c1(Obj *l, const uint8_t *s, size_t n) { l->n += s[n - 1]; return 0; }\nint32_t c2(const Obj *l) { return l->n; }\n', ' Obj o = {5, {0}}; uint8_t a[2] = {1, 9}; printf("%d\\n", f(&o, a, 2));\n', '14\n')
run('other names on the C side', 'extern(c, struct tag) type Obj;\nunchecked extern(c, read) fn c_read(l: ref<read,Obj>) -> u8;\nexport(c) fn f(nonnull l: ref<read,Obj>, nonnull r: ref<read,u8>) -> u8 { let a = c_read(l);\n let b = read(r);\n if (a < b) { a } else { b } }\n',
    '#ifndef TAG\n#define TAG\nstruct tag { uint8_t v; };\n#endif\nuint8_t read(const struct tag *l);\n', 'uint8_t read(const struct tag *l) { return l->v; }\n', ' struct tag o = {5}; uint8_t b = 9, d = 3; printf("%d %d\\n", f(&o, &b), f(&o, &d));\n', '5 3\n')
run('char and void on the C side', U + 'c1(s: span<read,u8>, t: span<write,u8>) -> usize;\nexport(c) fn f(nonnull s: span<read,u8>, nonnull t: span<write,u8>) -> usize { c1(s, t) }\n', 'size_t c1(const char *s, size_t n, void *t, size_t k);\n',
    'size_t c1(const char *s, size_t n, void *t, size_t k) { ((char *)t)[0] = s[n - 1]; return k; }\n', ' uint8_t a[2] = {65, 66}, b[1] = {0}; size_t k = f(a, 2, b, 1); printf("%zu %c\\n", k, b[0]);\n', '1 B\n')
# ---- ranges that overlap: at least one is written
two = U + 'c1(a: span<write,u8>, b: span<{},u8>) -> usize;\n'
side = 'size_t c1(uint8_t *a, size_t n, {} *b, size_t k) {{ printf("called "); return n + k; }}\n'
for nm, m, body, drive, out, kind in (
    ('apart', 'read', '{ c1(s, t) }', 'f(a, 2, a + 2, 2)', 'called 4\n', 'run'), ('the same', 'read', '{ c1(s, t) }', 'f(a, 2, a, 2)', '', 'trap'), ('one byte', 'read', '{ c1(s, t) }', 'f(a, 3, a + 2, 2)', '', 'trap'),
    ('one byte, both written', 'write', '{ c1(s, t) }', 'f(a, 3, a + 2, 2)', '', 'trap'), ('inside', 'read', '{ c1(s, t) }', 'f(a, 6, a + 2, 1)', '', 'trap'), ('around', 'read', '{ c1(s, t) }', 'f(a + 2, 1, a, 6)', '', 'trap'),
    ('an empty one inside', 'read', '{ c1(s, t) }', 'f(a, 6, a + 2, 0)', 'called 6\n', 'run'),
    ('parts, by a number', 'read', '{ let n = len(t);\n if (n <= usize(4) && usize(4) <= len(s)) { c1(subspan(s, usize(0), n), subspan(s, len(s) - usize(4), usize(4))) } else { usize(0) } }', 'f(a, 6, b, 2)', 'called 6\n', 'run'),
    ('parts that meet, by a number', 'read', '{ let n = len(t);\n if (n <= usize(4) && usize(4) <= len(s)) { c1(subspan(s, usize(0), n), subspan(s, len(s) - usize(4), usize(4))) } else { usize(0) } }', 'f(a, 6, b, 3)', '', 'trap')):
    c = 'const uint8_t' if m == 'read' else 'uint8_t'
    run('overlap: ' + nm, two.format(m) + SP + body + '\n', f'size_t c1(uint8_t *a, size_t n, {c} *b, size_t k);\n', side.format(c), f' uint8_t a[8] = {{0}}, b[8] = {{0}}; (void)b; printf("%zu\\n", {drive});\n', out, kind)
rr = U + 'c1(a: span<read,u8>, b: span<read,u8>) -> usize;\n' + SP + '{ c1(s, t) }\n'
run('overlap: both are read', rr, 'size_t c1(const uint8_t *a, size_t n, const uint8_t *b, size_t k);\n', 'size_t c1(const uint8_t *a, size_t n, const uint8_t *b, size_t k) { return n + k; }\n', ' uint8_t a[4] = {0}; printf("%zu\\n", f(a, 3, a + 1, 3));\n', '6\n')
OO = O + 'fn g(a: ref<{0},Obj>, b: ref<{1},Obj>) -> i32 {{ c1(a, b) }}\n' + U + 'c1(a: ref<{0},Obj>, b: ref<{1},Obj>) -> i32;\nexport(c) fn f(nonnull a: ref<{0},Obj>, nonnull b: ref<{1},Obj>) -> i32 {{ g(a, b) }}\n'
for nm, m, w, d, out, kind in (('two objects', 'write', 'write', 'f(&x, &y)', '1\n', 'run'), ('one object, both written', 'write', 'write', 'f(&x, &x)', '', 'trap'), ('one object, one written', 'write', 'read', 'f(&x, &x)', '', 'trap'), ('one object, both read', 'read', 'read', 'f(&x, &x)', '1\n', 'run')):
    a, b = ['const Obj *' if k == 'read' else 'Obj *' for k in (m, w)]
    run('objects: ' + nm, OO.format(m, w), OBJ + f'int32_t c1({a}a, {b}b);\n', f'int32_t c1({a}a, {b}b) {{ (void)a; (void)b; return 1; }}\n', f' Obj x = {{0}}, y = {{0}}; (void)y; printf("%d\\n", {d});\n', out, kind)
# ---- the declaration and the header of the product do not agree
ok = ('uint32_t c1(const uint8_t *s, size_t n, uint32_t x);\n', 'uint32_t c1(const uint8_t *s, size_t n, uint32_t x) { return s[0] + (uint32_t)n + x; }\n')
mm = U + 'c1(s: span<read,u8>, x: u32) -> u32;\nexport(c) fn f(nonnull s: span<read,u8>, x: u32) -> u32 { c1(s, x) }\n'
dr = ' uint8_t a[2] = {1, 2}; printf("%u\\n", (unsigned)f(a, 2, 3));\n'
run('header: agrees', mm, *ok, dr, '6\n')
for nm, h in (('const is missing', 'uint32_t c1(uint8_t *s, size_t n, uint32_t x);\n'), ('other elements', 'uint32_t c1(const uint16_t *s, size_t n, uint32_t x);\n'), ('one argument less', 'uint32_t c1(const uint8_t *s, size_t n);\n'),
              ('one argument more', 'uint32_t c1(const uint8_t *s, size_t n, uint32_t x, int y);\n'), ('smaller argument', 'uint32_t c1(const uint8_t *s, size_t n, uint16_t x);\n'), ('other sign', 'uint32_t c1(const uint8_t *s, size_t n, int32_t x);\n'),
              ('larger result', 'uint64_t c1(const uint8_t *s, size_t n, uint32_t x);\n'), ('no result', 'void c1(const uint8_t *s, size_t n, uint32_t x);\n'), ('no prototype', 'uint32_t c1();\n'), ('not declared', ''), ('length as unsigned', 'uint32_t c1(const uint8_t *s, unsigned n, uint32_t x);\n')):
    run('header: ' + nm, mm, h, '', dr, '', 'mismatch')
run('header: a result that unit hides', U + 'c1(x: u32) -> unit;\nexport(c) fn f(x: u32) -> unit { c1(x) }\n', 'int c1(uint32_t x);\n', '', ' f(1);\n', '', 'mismatch')


def one(a):
    (name, unit, head, sidec, drive, out, kind), make, cc = a
    with tempfile.TemporaryDirectory() as d:
        open(d + '/lib.h', 'w').write(H + head + '#endif\n')
        open(d + '/u.nl', 'w').write(unit)
        os.mkdir(d + '/g')
        q = subprocess.run(make.format(src=d + '/u.nl', dir=d + '/g', h=d + '/lib.h'), shell=True, capture_output=True, text=True, cwd=d)
        if q.returncode: return name, cc, kind, 'refused', (q.stderr or q.stdout).strip()[:160]
        hs = [os.path.basename(x) for x in glob.glob(d + '/g/*.h')]
        open(d + '/side.c', 'w').write('#include "lib.h"\n#include <stdio.h>\n' + sidec)
        open(d + '/drive.c', 'w').write(D % hs[0] + drive + ' return 0; }\n')
        for opt in (['-O0'], ['-O2'], ['-O1', '-fsanitize=undefined', '-fsanitize-trap=undefined'] if cc.startswith('clang') else ['-O1', '-fsanitize=address,undefined', '-fno-sanitize-recover=all']):
            C = [cc, '-std=c17', *opt, '-I' + d, '-I' + d + '/g']
            objs = []
            for f in [*glob.glob(d + '/g/*.c')] + ([] if kind == 'mismatch' else [d + '/side.c', d + '/drive.c']):
                q = subprocess.run([*C, '-c', f, '-o', f + '.o'], capture_output=True, text=True)
                objs.append(f + '.o')
                if q.returncode:
                    if kind == 'mismatch': break
                    return name, cc, kind, 'WRONG', opt[0] + ' does not compile: ' + q.stderr.strip()[:200]
            if kind == 'mismatch':
                if q.returncode: continue
                return name, cc, kind, 'WRONG', opt[0] + ' compiles'
            q = subprocess.run([*C, *objs, '-o', d + '/x'], capture_output=True, text=True)
            if q.returncode: return name, cc, kind, 'WRONG', 'does not link: ' + q.stderr.strip()[-200:]
            p = subprocess.run([d + '/x'], capture_output=True, text=True)
            if p.stdout != out or (p.returncode == 0) != (kind == 'run') or 'runtime error' in p.stderr or 'AddressSanitizer' in p.stderr:
                return name, cc, kind, 'WRONG', f'{opt[0]} exit {p.returncode}: {p.stdout!r}, not {out!r} {p.stderr[:120]}'
        return name, cc, kind, 'right', ''


if __name__ == '__main__':
    make = sys.argv[sys.argv.index('--make') + 1]
    ccs = sys.argv[sys.argv.index('--cc') + 1].split(',') if '--cc' in sys.argv else ['gcc-14']
    with ThreadPoolExecutor(4) as e: Z = list(e.map(one, [(r, make, c) for c in ccs for r in R]))
    print('| unit | C compiler | kind | result | |\n| --- | --- | --- | --- | --- |')
    for z in Z: print('| ' + ' | '.join(x.replace('\n', ' ').replace('|', '/') for x in z) + ' |')
    print(len(Z), 'runs:', {k: sum(z[3] == k for z in Z) for k in ('right', 'refused', 'WRONG')})
