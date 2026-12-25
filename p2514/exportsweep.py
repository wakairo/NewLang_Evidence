"""python3 exportsweep.py COMPILER TREE [HOST]: every .nl of TREE, with each function that C can call exported.

A unit that passes CHECK as it is must become a C library that HOST compiles.
Prints each other end, by its code."""
import re, subprocess, sys, tempfile, os, collections
from concurrent.futures import ThreadPoolExecutor
A, T = sys.argv[1:3]; H = sys.argv[3] if len(sys.argv) > 3 else 'gcc-14'
F = [f for f in subprocess.run(['git', '-C', T, 'ls-files', '*.nl'], capture_output=True, text=True).stdout.split()]
V = r'(?:[iu](?:8|16|32|64)|m(?:8|16|32|64)|usize|bool|byte)'
OK = [(rf'{V}', ''), (rf'Option<{V}>', ''), (rf'Option<span<(?:read|write),\s*{V}>>', ''),
      (rf'ref<(?:read|write),\s*(?:{V}|Array<{V},\s*[1-9]\d*>)>', 'nonnull '), (rf'span<(?:read|write),\s*{V}>', 'nonnull ')]
def split(s):
    out, d, cur = [], 0, ''
    for ch in s:
        d += (ch in '<(') - (ch in '>)')
        if ch == ',' and d == 0: out.append(cur); cur = ''
        else: cur += ch
    return out + ([cur] if cur.strip() else [])
def export(t):
    n = 0
    def one(m):
        nonlocal n
        name, params, result = m.group(1), m.group(2), m.group(3)
        if name == 'main' or not re.fullmatch(V + '|unit', result.strip()): return m.group(0)
        ps = []
        for p in split(params):
            q = re.fullmatch(r'\s*(\w+)\s*:\s*(.*?)\s*', p, re.S)
            mark = q and next((k for r, k in OK if re.fullmatch(r, q.group(2))), None)
            if mark is None: return m.group(0)
            ps.append(f'{mark}p_{q.group(1)}: {q.group(2)}' if 0 else f'{mark}{q.group(1)}: {q.group(2)}')
        n += 1
        return f'export(c) fn {name}({", ".join(ps)}) -> {result}{{'
    return re.sub(r'^fn\s+(\w+)\s*\(([^()]*)\)\s*->\s*([^{]*?)\{', one, t, flags=re.M), n
def r(*a):
    try: return subprocess.run(a, capture_output=True, text=True, timeout=120, errors='replace')
    except subprocess.TimeoutExpired: return None
def go(f):
    t, n = export(open(os.path.join(T, f), errors='replace').read())
    if not n: return None
    if r(A, '--check', os.path.join(T, f)).returncode: return ('refused as it is', f, n)
    with tempfile.TemporaryDirectory() as d:
        open(d + '/x.nl', 'w').write(t)
        q = r(A, '--emit-c-library', d + '/x', d + '/x.nl')
        if q is None: return ('timeout', f, n)
        if q.returncode:
            m = re.search(r'\[([\w-]+)\]', q.stderr)
            return (f'{q.returncode} {m.group(1) if m else q.stderr[-300:]}', f, n)
        g = r(H, '-std=c17', '-O1', '-Wall', '-Wextra', '-Werror', '-c', d + '/x.c', '-o', '/dev/null')
        return ('ok' if g.returncode == 0 else 'C: ' + g.stderr[:300], f, n)
with ThreadPoolExecutor(4) as e: R = [x for x in e.map(go, F) if x]
C = collections.defaultdict(list)
for k, f, n in R: C[k].append((f, n))
for k, v in sorted(C.items(), key=lambda x: -len(x[1])): print(len(v), 'units', sum(n for _, n in v), 'functions', k, [f for f, _ in v[:3]])
