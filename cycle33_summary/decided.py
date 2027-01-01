"""Tの choose.py（track-t-memo の archive/cycle33-sets/）の正しい物のうち、全部の定義が本体なしで決まった数。
decided.py CHOOSE.PYの置き場所 NEW OLD [種]"""
import collections, json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
where, *tools = sys.argv[1:4]
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
sys.path.insert(0, where)
import choose


def one(s):
    src, ok, _, kind = choose.make(s)
    if not ok:
        return None
    out = []
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'x.nl')
        open(f, 'w').write(src)
        for b in tools:
            if subprocess.run([b, '--check', f], capture_output=True).returncode:
                out.append('refused')
                continue
            text = subprocess.run([b, '--audit-summaries', f], capture_output=True, text=True).stdout
            made = [j['decided'] for j in map(json.loads, text.splitlines()) if 'definition' in j]
            out.append('bodies' if 'bodies' in made else 'summaries')
    return kind[-1], out


count = collections.Counter()
with ThreadPoolExecutor(4) as pool:
    for r in pool.map(one, range(seed * 10**6, seed * 10**6 + 1500)):
        if r:
            for name, x in zip(('new', 'old'), r[1]):
                count[name, r[0], x] += 1
for k in sorted(count):
    print(*k, count[k])
