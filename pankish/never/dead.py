"""dead.py INSTRUMENTED_NEWLANGC FILE-LIST: which arms of if and match the compiler can prove unreachable.
The instrument is dead.patch on main a5341244. It only reports; what is accepted does not change.
An arm is dead when every visit of the check says so. An arm inside a dead arm is not counted again."""
import os, subprocess, sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
N, L = sys.argv[1:]
def one(p):
    try: r = subprocess.run([N, '--check', p], capture_output=True, text=True, errors='replace', timeout=60, env=dict(os.environ, DEAD_ARMS='1'))
    except subprocess.TimeoutExpired: return p, None, {}
    v = defaultdict(set)
    for l in r.stderr.splitlines():
        if l.startswith('ARM '):
            _, mode, kind, a, b, arm, why, where, body, text = l.split(' ', 9)
            v[kind, int(a), int(b), int(arm), body, ' '.join(text.split())[:150], mode].add((why, where))
    return p, r.returncode, v
files = [l.strip() for l in open(L) if l.strip()]
with ThreadPoolExecutor(os.cpu_count()) as pool: got = list(pool.map(one, files))
ok = [(p, v) for p, c, v in got if c == 0]
print('files', len(files), 'accepted', len(ok), 'no end', sum(c is None for _, c, _ in got))
arms = Counter(); dead = Counter(); some = Counter(); filed = set(); files_some = set(); out = []
for p, v in ok:
    for (kind, a, b, arm, body, text, mode), s in sorted(v.items()):
        if mode == 'def':
            arms[kind] += 1
            if all(w != 'live' for w, _ in s) and any(o == 'outer' for _, o in s):
                w = sorted({w for w, _ in s}); dead[kind, w[0]] += 1; filed.add(p)
                out.append(('def', p, kind, arm, w[0], text))
        else:
            d = v.get((kind, a, b, arm, body, text, 'def'))
            if d and any(w == 'live' for w, _ in d) and any(w != 'live' and o == 'outer' for w, o in s):
                some[kind, 'every call' if all(w != 'live' for w, _ in s) else 'some calls'] += 1; files_some.add(p)
                out.append(('call', p, kind, arm, sorted(w for w, _ in s if w != 'live')[0], text))
print('arms checked in definitions', dict(arms), sum(arms.values()))
print('dead for every caller', dict(dead), sum(dead.values()), 'in files', len(filed))
print('live in the definition, dead in a call', dict(some), sum(some.values()), 'in files', len(files_some))
for o in out: print('\t'.join(map(str, o)))
