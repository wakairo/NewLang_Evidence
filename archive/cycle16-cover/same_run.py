#!/usr/bin/env python3
"""same_run.py OLD_NEWLANGC NEW_NEWLANGC TREE: do the C of the special route and the C of the ordinary route do the same (#2476)?

For every .nl with LiveTail that both write: `old` is the file as it stands under OLD, `new` the file with the struct declared under NEW. Both run with a malloc and a free that write down every request, and at every release which block it is and what the node in it holds: the link, as the number of the block that it points to, and the number. Once plainly and once with each allocation refused."""
import collections
import glob
import os
import subprocess
import sys
import tempfile
sys.argv, ARGS = ['purposes.py', '/bin/true', '/', '0', '0'], sys.argv
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'purposes.py')).read().replace('\nmain()\n', '\n')
exec(src)
LOG = '''#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
void *__real_malloc(size_t); void __real_free(void *);
static struct { unsigned char *p; size_t n; int live; } B[64]; static int k_;
void *__wrap_malloc(size_t n) { const char *f = getenv("FAIL"); if (k_ == (f ? atoi(f) : -1)) { k_++; B[k_ - 1].p = 0; puts("refused"); return NULL; }
 unsigned char *p = __real_malloc(n); memset(p, 0xA5, n); B[k_].p = p; B[k_].n = n; B[k_].live = 1; printf("A%d:%zu\\n", k_++, n); return p; }
void __wrap_free(void *q) { for (int i = 0; i < k_; i++) if (B[i].p == q && B[i].live) { printf("F%d:", i);
  const int first = atoi(getenv("FIRST")); uintptr_t v; int hit = -1; memcpy(&v, B[i].p + (first ? 8 : 16), 8);
  for (int m = 0; m < k_; m++) if (B[m].p && v == (uintptr_t)B[m].p) hit = m;
  if (hit >= 0) printf(" @%d%s", hit, B[hit].live ? "" : "dead"); else printf(" -");
  printf(" %u", B[i].p[first ? 16 : 0]);
  puts(""); B[i].live = 0; return; } puts("F of an unknown block"); }
__attribute__((destructor)) static void end(void) { for (int i = 0; i < k_; i++) if (B[i].live) printf("leaked %d\\n", i); }
'''


def go(d, i, nl, t):
    p = f'{d}/{i}'
    open(p + '.nl', 'w').write(t)
    q = subprocess.run([nl, p + '.nl'], capture_output=True, text=True)
    if q.returncode: return None
    open(p + '.c', 'w').write(q.stdout)
    q = subprocess.run(['gcc-14', '-std=gnu17', '-O0', '-w', '-fno-builtin', p + '.c', d + '/log.c', '-Wl,--wrap=malloc,--wrap=free', '-o', p], capture_output=True, text=True)
    if q.returncode: return 'no build'
    first = str(int(bool(re.search(r'struct \w+\s*\{\s*\w+\s*:\s*Option\s*<\s*ptr', t))))
    r = [subprocess.run([p], capture_output=True, text=True, env=dict(os.environ, FAIL=str(k), FIRST=first)) for k in range(-1, 4)]
    os.unlink(p)
    return [(x.returncode, x.stdout) for x in r]


def main2():
    old, new, tree = map(os.path.abspath, ARGS[1:4]); S = collections.Counter(); diff = []; T = {}
    for p in glob.glob(tree + '/**/*.nl', recursive=True):
        t = open(p, errors='replace').read()
        if re.search(r'\bLiveTail\b', t) and not re.search(r'struct\s+LiveTail', t) and '/b/' not in p and declared(t): T.setdefault(t, p)
    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(3) as ex:
        open(d + '/log.c', 'w').write(LOG)

        def one(a):
            i, (t, p) = a
            x, y = go(d, f'{i}o', old, t), go(d, f'{i}n', new, declared(t))
            return p, x, y
        for p, x, y in ex.map(one, enumerate(T.items())):
            k = 'neither writes C' if x is y is None else 'only the old' if y is None else 'only the new' if x is None else 'the same' if x == y else 'DIFFERENT'
            S[k] += 1; bad = y and any('leaked' in o or 'unknown' in o for _, o in y); S['new: leaked or a wrong release'] += bool(bad); S['new: a link to a dead block at a release'] += bool(y and any('dead' in o for _, o in y))
            if k in ('DIFFERENT', 'only the old') or bad: diff.append(f'- {os.path.relpath(p, tree)}: {k}')
            if k == 'DIFFERENT': diff.append(str([(a, b) for a, b in zip(x, y) if a != b][:1]))
    print(f'{len(T)} programs: {dict(S)}\n' + '\n'.join(diff[:40]))


main2()
