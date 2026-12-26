# 測定の後の追試（固定した原本の外）：指す先の型の食い違いを、ヘッダとの照合が止めるか
import os, subprocess, sys
N = os.path.abspath(sys.argv[1]); os.chdir(sys.argv[2])
def t(p, c, form, mode):
    ty = f'{form}<{mode},{p}>'; q = 'const ' if mode == 'read' else ''
    open('p.nl', 'w').write(f'unchecked extern(c) fn x_f(v: {ty}) -> i32;\nexport(c) fn go(nonnull v: {ty}) -> i32 {{ x_f(v) }}\n')
    open('p.h', 'w').write('#include <stdint.h>\n#include <stddef.h>\n' + f'int32_t x_f({q}{c} *v{", size_t n" if form == "span" else ""});\n')
    k = subprocess.run([N, '--emit-c-library', 'unit', 'p.nl', '--c-header', 'p.h'], capture_output=True, text=True); assert k.returncode == 0, k.stderr
    return ['stop' if subprocess.run([cc, '-std=c17', *w, '-fsyntax-only', '-I.', 'unit.c', 'unit_extern.c'], capture_output=True).returncode else 'pass'
            for cc in ('gcc-14', 'clang') for w in ((), ('-Wall', '-Wextra', '-Werror'))]
for p, c in [('i32','uint32_t'),('u32','int32_t'),('i16','uint16_t'),('u16','int16_t'),('i64','uint64_t'),('u64','int64_t'),('usize','int64_t'),
             ('i8','uint8_t'),('u8','int8_t'),('u8','char'),('i32','int32_t'),('u64','unsigned long long'),('u16','int32_t')]:
    print(p, '->', c, {f'{f} {m}': t(p, c, f, m) for f in ('ref', 'span') for m in ('read', 'write')})
