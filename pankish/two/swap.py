"""swap.py NEWLANGC: take one text for another, at every place where both are in scope.
Every use of a readable text (or of its struct) is replaced by each other one that the
function has, one at a time. Refused: the compiler stops it. Then a test against a model."""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
N = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); W = tempfile.mkdtemp()
NAMES = {  # function: the names of the texts that it has
 'place': {'copy_old': ['old', 'patch'], 'add_new': ['old', 'patch'], 'apply_place': ['old', 'patch']},
 'cut': {'apply_cut': ['old', 'patch', 'rest']},
 'owned': {'apply': ['old', 'patch'], 'apply_owned': [['old', 'patch'], ['a', 'b'], ['o', 'p'], ['x', 'y']]}}
TEST = r'''
#include "x.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int64_t model(const uint8_t *o, size_t on, const uint8_t *p, size_t pn, uint8_t *t, size_t cap) {
 size_t at = 0, to = 0;
 while (at < pn) { uint8_t k = p[at++]; if (k > 1 || at >= pn) return -1; size_t f = p[at++], n = f; const uint8_t *s;
  if (!k) { if (at >= pn) return -1; n = p[at++]; if (f > on || n > on - f) return -1; s = o + f; } else { if (n > pn - at) return -1; s = p + at; at += n; }
  if (n > cap - to) return -1; if (n) memcpy(t + to, s, n); to += n; }
 return to; }
int main(void) { srand(1); long good = 0; for (int i = 0; i < 200000; i++) {
 size_t on = 1 + rand() % 9, pn = 0, cap = rand() % 30; uint8_t o[9], p[64], a[30], b[30];
 for (size_t k = 0; k < on; k++) o[k] = rand();
 for (int k = rand() % 5; k > 0; k--) { if (rand() % 2) { p[pn++] = 0; p[pn++] = rand() % on; p[pn] = rand() % (on - p[pn - 1] + 1); pn++; } else { size_t n = rand() % 5; p[pn++] = 1; p[pn++] = n; while (n--) p[pn++] = rand(); } }
 if (pn && rand() % 5 == 0) p[rand() % pn] = rand() % 8;
 if (pn && rand() % 8 == 0) pn--;
 memset(a, 0, 30); memset(b, 0, 30); int64_t x = model(o, on, p, pn, a, cap), y = RUN(o, on, p, pn, b, cap); good += x > 0;
 if (x != y || (x > 0 && memcmp(a, b, x))) return 1; } printf("%ld", good); return 0; }
'''
def run(form, s):
    d = tempfile.mkdtemp(dir=W); open(d + '/x.nl', 'w').write(s)
    r = subprocess.run([N, '--emit-c-library', d + '/x', d + '/x.nl'], capture_output=True, text=True)
    if r.returncode: return 'refused', re.search(r'\[([\w-]+)\]', r.stderr)[1]
    open(d + '/t.c', 'w').write(TEST)
    r = subprocess.run(['clang', '-std=gnu17', '-w', '-O1', f'-DRUN=apply_{form}', d + '/t.c', d + '/x.c', '-o', d + '/t'], capture_output=True, text=True); assert r.returncode == 0, r.stderr
    r = subprocess.run([d + '/t'], capture_output=True, text=True, timeout=60)
    return ('passes the test', r.stdout) if r.returncode == 0 else ('compiles, wrong', '')
for form, fns in NAMES.items():
    s = open(f'{H}/{form}.nl').read(); jobs = []
    assert run(form, s)[0] == 'passes the test', form
    for fn, names in fns.items():
        i = s.index('{', s.index(f'fn {fn}(')); j = s.find('\n}\n', i)
        for group in names if isinstance(names[0], list) else [names]:
            for m in re.finditer(r'(?<![\w@|])(' + '|'.join(group) + r')\b(?![:|\w])(?! =)', s[i:j]):
                if re.search(r'let $', s[i:i + m.start()]): continue
                for other in group:
                    if other == m[1] or (other == 'rest' and s.index('let rest') + 0 > i + m.start() - 9): continue
                    line = s[:i + m.start()].count('\n') + 1
                    jobs.append((f'{line}: {m[1]} -> {other}: {s.split(chr(10))[line - 1].strip()[:90]}', s[:i + m.start()] + other + s[i + m.end():]))
    with ThreadPoolExecutor(4) as x: got = list(x.map(lambda k: (k[0], *run(form, k[1])), jobs))
    c = lambda w: sum(g[1] == w for g in got)
    print(f'{form}: {len(got)} mistakes; refused {c("refused")}; compiles and gives a wrong answer {c("compiles, wrong")}; compiles and passes the test {c("passes the test")}')
    for g in got: print('   ', *g, sep=' | ')
