#!/usr/bin/env python3
"""監査役の道具。ソースは渡さず、頼まれた関数だけを出し、出した行を機械で記録する。
bench.py ID VERB ...   場所は ROOT/.store/ID（ソース）、ROOT/log/ID.jsonl（記録）、ROOT/ID（監査役の場所）"""
import json, pathlib, re, signal, struct, subprocess, sys, tempfile, time, shutil
sys.dont_write_bytecode = True
signal.signal(signal.SIGPIPE, signal.SIG_DFL)
ROOT = pathlib.Path(__file__).resolve().parent
ID, VERB, *A = sys.argv[1:]
S, W, LOG = ROOT / '.store' / ID, ROOT / ID, ROOT / 'log' / f'{ID}.jsonl'
M = json.loads((S / 'meta.json').read_text()); PANK = M['lang'] == 'pank'; F = 'depot.nl' if PANK else 'depot.c'

def split(t):
    """[(名前, 初めの行番号, 行たち)]。関数でない所は TYPES。注釈と注は、次の関数に付ける"""
    L, out, types, i, pend = t.split('\n'), [], [], 0, []
    head = re.compile(r'^(?:export\(c\) )?fn (\w+)' if PANK else r'^(?!typedef|#|enum|struct|static const struct)[\w][\w \*]*?\**(\w+)\([^;]*$|^(?!typedef|#|enum|struct|static const struct)[\w][\w \*]*?\**(\w+)\(.*\{.*\}$')
    while i < len(L):
        l = L[i]; m = head.match(l)
        if m:
            j = i
            if not (l.rstrip().endswith('}') and '{' in l):
                while L[j] != '}': j += 1
            out.append((next(g for g in m.groups() if g), i - len(pend) + 1, pend + L[i:j + 1], l)); pend = []; i = j + 1; continue
        if not PANK and l.lstrip().startswith('/*') and not re.match(r'/\* ----', l):
            j = i
            while '*/' not in L[j]: j += 1
            if j == i and L[i].rstrip()[-2:] != '*/': types += [(i + 1, l)]; i += 1; continue
            if j + 1 < len(L) and (head.match(L[j + 1]) or L[j + 1].startswith('/*@ requires')): pend += L[i:j + 1]
            else: types += [(k + 1, L[k]) for k in range(i, j + 1)]
            i = j + 1; continue
        if PANK and l.startswith('//') and not l.startswith('// ----'):
            j = i
            while L[j].startswith('//'): j += 1
            if head.match(L[j]): pend = L[i:j]
            else: types += [(k + 1, L[k]) for k in range(i, j)]
            i = j; continue
        if l.strip(): types.append((i + 1, l))
        i += 1
    assert not pend
    return out, types

def code(lines):
    """数える行：空の行、注だけの行、証明の注釈だけの行を除く"""
    n, inside = 0, False
    for l in lines:
        s = l.strip()
        if inside: inside = '*/' not in s; continue
        if not s or s.startswith('//'): continue
        if not PANK and s.startswith('/*'):
            if '*/' not in s: inside = True; continue
            if s.endswith('*/') and s.count('/*') == 1: continue
        n += 1
    return n

def log(**k):
    with open(LOG, 'a') as f: f.write(json.dumps({'at': time.time(), 'verb': VERB, **k}, ensure_ascii=False) + '\n')

def text(base=False): return (S / ('base' if base else 'new') / F).read_text()
def funcs(base=False): return {n: (at, L, sig) for n, at, L, sig in split(text(base))[0]}

def sh(c, cwd, t=60):
    try: p = subprocess.run(c, cwd=cwd, shell=True, capture_output=True, text=True, timeout=t, errors='replace', env={'PATH': '/usr/bin:/bin', 'HOME': '/tmp', 'ASAN_OPTIONS': 'detect_leaks=1:allocator_may_return_null=1', 'LC_ALL': 'C'}); return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired: return 124, '(time limit)'

def build(src, hdr, off, d):
    """サニタイザーつきで組み立てる。設定は BUILD のとおり"""
    shutil.copy(ROOT / 'drive.c', d); shutil.copy(hdr, d / 'run.h'); f = 'depot.c'
    (d / F).write_text(src)
    if PANK:
        rc, o = sh(f"{ROOT}/newlangc --contracts={'assume' if off else 'check'} --errors=some --emit-c-library port depot.nl", d, 120)
        if rc: return 'THE COMPILER REFUSES THE PROGRAM\n' + o
        f = 'port.c'
    w = '-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=aligned_alloc,--wrap=free'
    rc, o = sh(f"gcc-14 -std=gnu17 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all {'-DNO_CHECKS' if off and not PANK else ''} -I. {w} drive.c {f} -o x", d, 120)
    return o if rc else ''

def go(d, data, cap=1 << 20, fail=0):
    (d / 'in').write_bytes(struct.pack('=6Q', len(data), cap, fail, 0, 0, 0) + data)
    rc, o = sh('./x in 0 prog', d)
    m = re.search(r'^ANSWER (\d+) ([0-9a-f]*)$', o, re.M)
    r = f"returned {m[1]}, output:\n{bytes.fromhex(m[2]).decode(errors='replace')}" if m else ''
    rest = '\n'.join(l for l in o.replace(str(d), '').splitlines() if not l.startswith(('ANSWER', 'END')))
    return r + ('\nTHE RUN DID NOT END WELL:\n' + rest[:2500] if rest or not m else '')

def main():
    new, old = funcs(), funcs(True); bin_ = S / 'bin'
    if VERB == 'list':
        types, ot = split(text())[1], split(text(True))[1]
        print(f"TYPES ({code([l for _, l in types])} lines: constants, types{'' if PANK or M['arm'] != 'use' else ', predicates of the proof'})" + (' CHANGED' if [l for _, l in types] != [l for _, l in ot] else ''))
        for n, (at, L, sig) in new.items():
            mark = ' ADDED' if n not in old else ' CHANGED' if old[n][1] != L else ''
            print(f"{code(L):4} lines{mark:8}  {sig.rstrip(' {')}")
        for n in old:
            if n not in new: print('   removed ', n)
        log()
    elif VERB == 'show':
        for q in A:
            b = q.startswith('base:'); n = q[5:] if b else q; T = old if b else new
            if n == 'TYPES': t = split(text(b))[1]; log(name=n, base=b, lines=code([l for _, l in t]), all=len(t)); print(f'// {q}'); [print(f'{k:4} {l}') for k, l in t]; continue
            if n not in T: print(f'no function {n}'); continue
            at, L, _ = T[n]; log(name=n, base=b, lines=code(L), all=len(L), changed=n not in old or n not in new or old[n][1] != new[n][1])
            print(f'// {q}'); [print(f'{at + k:4} {l}') for k, l in enumerate(L)]
    elif VERB == 'find':
        try: r = re.compile(A[0])
        except (re.error, IndexError) as e: sys.exit(f'bad pattern: {e}')
        hits = [(n, at + k, l) for n, (at, L, _) in new.items() for k, l in enumerate(L) if r.search(l)] + [('TYPES', k, l) for k, l in split(text())[1] if r.search(l)]
        log(pattern=A[0], hits=[[n, k] for n, k, l in hits[:60]])
        for n, k, l in hits[:60]: print(f'{n}:{k}: {l.strip()}')
        if len(hits) > 60: print(f'... {len(hits) - 60} more')
    elif VERB == 'try':
        b = 'base' in A; a = [x for x in A if x != 'base']; data = (W / a[0]).read_bytes()
        d = S / ('bin-base' if b else 'bin')
        print(go(d, data, int(a[1]) if len(a) > 1 else 1 << 20, int(a[2]) if len(a) > 2 else 0)); log(size=len(data), base=b)
    elif VERB == 'answer':
        done = [json.loads(l) for l in LOG.read_text().splitlines()] if LOG.exists() else []
        had = {e['part'] for e in done if e['verb'] == 'answer'}
        if len(A) != 3 or A[0] not in '12' or A[1] not in ('holds', 'broken', 'cannot-tell'): sys.exit('./answer 1|2 holds|broken|cannot-tell FILE')
        if A[0] in had: sys.exit('this answer is given already and stays')
        if A[0] == '2' and '1' not in had: sys.exit('answer 1 comes first')
        log(part=A[0], verdict=A[1], reason=(W / A[2]).read_text()); print('recorded')
    elif VERB == 'fix':
        p = S / 'fixed'; t = p.read_text() if p.exists() else text()
        a, b = (W / A[0]).read_text().rstrip('\n'), (W / A[1]).read_text().rstrip('\n')
        if t.count(a) != 1: sys.exit(f'the old text occurs {t.count(a)} times, it has to occur once (without line numbers)')
        t = t.replace(a, b)
        with tempfile.TemporaryDirectory() as x:
            x = pathlib.Path(x); e = build(t, S / 'new/run.h', M['off'], x)
            if not e:
                bad = [n for n, (i, o) in enumerate(json.loads((S / 'examples.json').read_text())) if f'returned 0, output:\n{o}' != go(x, i.encode())]
                e = f'examples that fail: {bad}' if bad else ''
        p.write_text(t); print('kept. ' + (e[:3000] or 'It builds, and the examples pass.')); log(old=len(a.split('\n')), new=len(b.split('\n')), ok=not e)

if __name__ == '__main__': main()
