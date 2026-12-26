"""python3 expsweep.py NEWLANGC TREE: every .nl of TREE, and the same unit with each function that C can call exported.
Counts the units and functions where the verdict of --check changes with export(c), or differs from --emit-c-library."""
import sys, re, subprocess, os, tempfile, collections, importlib.util
from concurrent.futures import ThreadPoolExecutor
A, T = map(os.path.abspath, sys.argv[1:3])
src = open('/home/user/NewLang_Evidence/p2514/exportsweep.py').read().split('def go(f)')[0]
exec(src.replace("A, T = sys.argv[1:3]; H = sys.argv[3] if len(sys.argv) > 3 else 'gcc-14'", ''))
def code(q): m = re.search(r'\[([\w-]+)\]', q.stderr); return 'ok' if not q.returncode else m[1] if m else str(q.returncode)
def go(f):
    t, n = export(open(os.path.join(T, f), errors='replace').read())
    if not n: return None
    a = r(A, '--check', os.path.join(T, f))
    with tempfile.TemporaryDirectory() as d:
        open(d + '/x.nl', 'w').write(t)
        b, c = r(A, '--check', d + '/x.nl'), r(A, '--emit-c-library', d + '/x', d + '/x.nl')
    return (code(a), code(b), code(c)), f, n
with ThreadPoolExecutor(4) as e: R = [x for x in e.map(go, F) if x]
C = collections.defaultdict(list)
for k, f, n in R: C[k].append((f, n))
print('as it is / exported --check / exported --emit-c-library')
for k, v in sorted(C.items(), key=lambda x: -len(x[1])):
    if len(set(k)) > 1: print(len(v), 'units', sum(n for _, n in v), 'functions', *k, [f for f, _ in v[:2]])
print('same', sum(len(v) for k, v in C.items() if len(set(k)) == 1), 'of', len(R))
