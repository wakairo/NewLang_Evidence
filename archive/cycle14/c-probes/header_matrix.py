#!/usr/bin/env python3
# 使い方: header_matrix.py NEWLANGC   （今いる場所に作業用のファイルを書く）
# 整数の型9つ × ref・span・混ざった呼出し × read・write × Cの指す先の型15 の810通りを、
# §31.2（void はどの要素の型も通る）から作った期待と、gcc-14 と clang の両方で比べる。
import itertools, subprocess, sys
N = sys.argv[1]
INTS = {'u8': 'uint8_t', 'i8': 'int8_t', 'u16': 'uint16_t', 'i16': 'int16_t', 'u32': 'uint32_t',
        'i32': 'int32_t', 'u64': 'uint64_t', 'i64': 'int64_t', 'usize': 'size_t'}
CTYPES = ['uint8_t', 'int8_t', 'char', 'signed char', 'unsigned char', 'void', 'uint16_t', 'int16_t',
          'uint32_t', 'int32_t', 'uint64_t', 'int64_t', 'size_t', 'long long', 'bool']

def run(program, header):
    open('a.nl', 'w').write(program)
    open('a.h', 'w').write('#include <stdint.h>\n#include <stddef.h>\n#include <stdbool.h>\n' + header)
    r = subprocess.run([N, '--emit-c-library', 'o', 'a.nl', '--c-header', 'a.h'], capture_output=True, text=True)
    if r.returncode:
        return 'EMIT ' + r.stderr[:100]
    return tuple(subprocess.run([c, '-std=c17', '-fsyntax-only', 'o_extern.c'], capture_output=True).returncode == 0
                 for c in ('gcc-14', 'clang'))

total = bad = 0
for pt, mode, form, ct in itertools.product(INTS, ('read', 'write'), ('ref', 'span', 'mix'), CTYPES):
    q = 'const ' if mode == 'read' else ''
    if form == 'ref':
        prm, cp = f'p: ref<{mode},{pt}>', f'{q}{ct} *'
    elif form == 'span':
        prm, cp = f'p: span<{mode},{pt}>', f'{q}{ct} *, size_t'
    else:
        prm, cp = f'b: span<read,u8>, p: ref<{mode},{pt}>', f'const char *, size_t, {q}{ct} *'
    a = 'b, p' if form == 'mix' else 'p'
    entry = prm.replace('b:', 'nonnull b:').replace('p:', 'nonnull p:')
    got = run(f'unchecked extern(c) fn cf({prm}) -> i32;\nexport(c) fn f() -> i32 {{ i32(0) }}\n'
              f'fn g({prm}) -> i32 {{ cf({a}) }}\nexport(c) fn h({entry}) -> i32 {{ g({a}) }}',
              f'int32_t cf({cp});\n')
    same = INTS[pt] == ct or (pt == 'usize' and ct == 'uint64_t') or (pt == 'u64' and ct == 'size_t')
    want = ct == 'void' or same or (pt in ('u8', 'i8') and ct in ('char', 'signed char', 'unsigned char', 'uint8_t', 'int8_t'))
    total += 1
    if got != (want, want):
        bad += 1
        print(pt, mode, form, ct, '期待', want, '結果', got)
print('通り', total, '期待と違う', bad)
sys.exit(bad != 0)
