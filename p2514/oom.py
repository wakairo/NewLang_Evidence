"""OOM_SO=... python3 oom.py COMPILER SOURCE [LIMIT]: fail each allocation of the compiler once while it makes a C library.

A failed run must say so and leave no file; a run that ends well must leave the right files."""
import collections, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
c, f = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); L = int(sys.argv[3]) if len(sys.argv) > 3 else 4000
E = dict(os.environ, LD_PRELOAD=os.environ['OOM_SO'])
def go(**v):
    with tempfile.TemporaryDirectory() as d:
        q = subprocess.run([c, '--emit-c-library', 'x', f], cwd=d, capture_output=True, env=dict(E, **v))
        return q, {n: open(f'{d}/{n}', 'rb').read() for n in sorted(os.listdir(d))}
q, right = go(OOM_COUNT='1'); n = int(q.stderr.split()[-1]); print('allocations', n)
def one(k):
    q, files = go(OOM_AT=str(k)); e = q.stderr.decode(errors='replace')
    return (q.returncode, 'memory' in e.lower() or 'RESOURCE' in e, 'right files' if files == right else 'no file' if not files else 'WRONG FILES ' + ' '.join(files)), k, e[:120]
C = collections.defaultdict(list)
with ThreadPoolExecutor(4) as p:
    for key, k, e in p.map(one, range(1, n + 1) if n <= L else sorted(random.Random(1).sample(range(1, n + 1), L))): C[key].append((k, e))
for k, v in sorted(C.items(), key=lambda x: -len(x[1])): print(len(v), k, v[0])
