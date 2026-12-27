"""native.py NEWLANGC Pankish_Style.md: runs examples 1b, 1c, 2a and 2c as C libraries.
1. All 256 numbers through state and number, as they are and after a forgotten change.
2. 2a and 2c on every text of up to 6 characters and every start and end up to 8."""
import re, subprocess, sys, tempfile
N, D = sys.argv[1:]; W = tempfile.mkdtemp(); bad = 0
ex = {m[1]: m[2] for m in re.finditer(r'```pank (\w+)\n(.*?)```', open(D).read(), re.S)}
def run(name, pank, c, cc, *o):
    open(W + '/x.nl', 'w').write(pank); open(W + '/m.c', 'w').write('#include "x.c"\n' + c)
    r = subprocess.run([N, *[a for a in o if a.startswith('--')], '--emit-c-library', W + '/x', W + '/x.nl'], capture_output=True, text=True); assert r.returncode == 0, r.stderr
    f = ['-fsanitize=address,undefined'] if cc == 'gcc-14' else []
    r = subprocess.run([cc, '-std=gnu17', '-O2', '-w', *f, W + '/m.c', '-o', W + '/m'], capture_output=True, text=True); assert r.returncode == 0, r.stderr
    r = subprocess.run([W + '/m'], capture_output=True, text=True); return r.returncode, r.stdout.strip()
def said(name, got, want):
    global bad
    bad += got != want; print('as said' if got == want else 'NOT AS SAID', '|', name, '|', got)
KIND = 'fn kind(n: u8) -> u8 { match state(n) { %s } }\nexport(c) fn see(n: u8) -> u8 { kind(n) }\nexport(c) fn back(n: u8) -> u8 { number(state(n)) }\nexport(c) fn test() -> unit { table() }\n'
three = KIND % 'Size => { u8(83) }, Data => { u8(68) }, End => { u8(69) },'
four = KIND % 'Size => { u8(83) }, Note => { u8(78) }, Data => { u8(68) }, End => { u8(69) },'
C = r'''#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>
#define TRY(e) ({ int p = fork(), s; if (!p) { fclose(stderr); e; _exit(0); } waitpid(p, &s, 0); s != 0; })
int main(void) { for (int n = 0, stops = 0; n < 256; ++n) { int f[2]; pipe(f); unsigned char c = 0, b = 0;
  if (!TRY(c = see(n); b = back(n); write(f[1], &c, 1); write(f[1], &b, 1))) { read(f[0], &c, 1); read(f[0], &b, 1); printf("%d:%c%d ", n, c, b); } else ++stops;
  close(f[0]); close(f[1]); if (n == 255) printf("stops:%d ", stops); }
  printf("table:%s", TRY(test()) ? "stops" : "ok"); }'''
def sub(s, *ab):
    for a, b in ab: assert s.count(a) >= 1, a; s = s.replace(a, b, 1)
    return s
base = ex['1b'] + ex['1c']
new = sub(base, ('{ Size, Data, End }', '{ Size, Note, Data, End }'), ('Size => { u8(0) }, Data => { u8(1) }, End => { u8(2) },', 'Size => { u8(0) }, Note => { u8(1) }, Data => { u8(2) }, End => { u8(3) },'),
    ('Size => { false },', 'Size => { false }, Note => { false },'), ('        End => { unit },', '        Note => { unit }, End => { unit },'),
    ('let data = number(State::Data);', 'let note = number(State::Note);\n let data = number(State::Data);'), ('data == u8(1) && end == u8(2)', 'note == u8(1) && data == u8(2) && end == u8(3)'),
    ('let c = number(state(u8(2)));', 'let c = number(state(u8(2)));\n let d = number(state(u8(3)));'), ('c == u8(2)); ', 'c == u8(2) && d == u8(3)); '))
right = sub(new, ('return State::Data; } else { unit };\n    assert(n == u8(2))', 'return State::Note; } else { unit };\n    if (n == u8(2)) { return State::Data; } else { unit };\n    assert(n == u8(3))'))
both = sub(right, ('return State::Note', 'return State::XX'), ('return State::Data', 'return State::Note'), ('return State::XX', 'return State::Data'), ('Note => { u8(1) }, Data => { u8(2) }', 'Note => { u8(2) }, Data => { u8(1) }'))
E2 = 'export(c) fn a(nonnull b: span<read,u8>, start: usize, end: usize) -> usize { trimmed_end(b, start, end) }\nexport(c) fn c(nonnull b: span<read,u8>, start: usize, end: usize) -> usize { match trimmed_at(b, start, end) { None => { usize(99) }, Some(x) => { x }, } }\n'
C2 = r'''#include <stdio.h>
int main(void) { long same = 0, none = 0, wrong = 0; unsigned char t[6];
  for (int n = 0; n <= 6; ++n) for (int m = 0; m < 1 << n; ++m) { for (int i = 0; i < n; ++i) t[i] = m >> i & 1 ? 32 : 65;
    for (size_t s = 0; s <= 8; ++s) for (size_t e = 0; e <= 8; ++e) { size_t x = c(t, n, s, e); int out = s > e || e > n;
      if (out) x == 99 ? ++none : ++wrong; else x == a(t, n, s, e) ? ++same : ++wrong; } }
  printf("same %ld, refused with None %ld, wrong %ld, abcDEF: %zu", same, none, wrong, a((unsigned char *)"abcDEF   xyz", 12, 3, 9)); }'''
for cc in ['gcc-14', 'clang']:
    said(f'{cc}, 1b', run('', base + three, C, cc)[1], '0:S0 1:D1 2:E2 stops:253 table:ok')
    said(f'{cc}, Note added, all changed', run('', right + four, C, cc)[1], '0:S0 1:N1 2:D2 3:E3 stops:252 table:ok')
    said(f'{cc}, Note added, state forgotten', run('', new + four, C, cc)[1], '0:S0 1:D2 2:E3 stops:253 table:stops')
    said(f'{cc}, Note added, state and number wrong alike', run('', both + four, C, cc)[1], '0:S0 1:D1 2:N2 3:E3 stops:252 table:stops')
    said(f'{cc}, 2a and 2c', run('', ex['2a'] + ex['2b'] + ex['2c'] + E2, C2, cc)[1], 'same 2815, refused with None 7472, wrong 0, abcDEF: 6')
sys.exit(bool(bad))
