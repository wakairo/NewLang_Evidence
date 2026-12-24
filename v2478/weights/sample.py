"""OSS 4つから関数を無作為に50ずつ選ぶ。python3 -I sample.py SRC_DIR VULN_JSON OUT_DIR
SRC_DIR には展開した curl-8.24.0、sqlite-src-3550000、zlib 1.3.2、musl-1.2.6 を置く。関数の本文は OUT_DIR/functions/ に出す（証拠には一覧だけを残す）。"""
import json, pathlib, random, re, sys
S, VJ, O = map(pathlib.Path, sys.argv[1:4]); SEED = 2478
def files(name):
    d = next(p for p in S.iterdir() if p.name.startswith(name))
    if name == 'curl': fs = [*(d / 'lib').rglob('*.c'), *(d / 'src').rglob('*.c')]
    elif name == 'sqlite': fs = [p for p in (d / 'src').glob('*.c') if not re.match(r'test|tclsqlite', p.name)]
    elif name == 'zlib': fs = list(d.glob('*.c'))
    else: fs = [p for r in ('src', 'ldso', 'crt') for p in (d / r).rglob('*.c')]
    return d, sorted(fs)
BL = lambda m: re.sub(r'[^\n]', ' ', m.group(0))
def funcs(path):
    """深さ0で、`)` の後（属性などを挟んでよい）に始まる { … } を関数とみなす。#else 側は消して括弧を釣り合わせる"""
    raw = path.read_text(errors='replace'); t = re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'', BL, raw, flags=re.S)
    out, st, cont = [], [], False
    for l in t.split('\n'):
        m = re.match(r'\s*#\s*(\w+)', l); d = m and m.group(1); hide = cont or bool(m) or any(st)
        if d in ('if', 'ifdef', 'ifndef'): st.append(False)
        elif d in ('else', 'elif') and st: st[-1] = True
        elif d == 'endif' and st: st.pop()
        cont = (cont or bool(m)) and l.endswith('\\'); out.append(' ' * len(l) if hide else l)
    t = '\n'.join(out); depth = start = 0; r = []; cur = None
    for m in re.finditer(r'[{};]', t):
        c = m.group(0)
        if c == '{':
            if depth == 0:
                head = t[start:m.start()]; h = head.strip(); pre = h.split('(')[0]; nm = re.search(r'(\w+)\s*$', pre)
                cur = (nm.group(1), start + len(head) - len(head.lstrip())) if '(' in h and nm and '=' not in pre else None
            depth += 1
        elif c == '}':
            depth -= 1
            if depth < 0: return r, False
            if depth == 0:
                if cur: r.append((cur[0], raw.count('\n', 0, cur[1]) + 1, raw.count('\n', 0, m.end()) + 1))
                start = m.end()
        elif depth == 0: start = m.end()
    return r, depth == 0
rnd = random.Random(SEED); rows = []; (O / 'functions').mkdir(parents=True, exist_ok=True)
for name in ('curl', 'sqlite', 'zlib', 'musl'):
    d, fs = files(name); al = []; bad = []
    for p in fs:
        r, ok = funcs(p); bad += [] if ok else [p.name]; al += [(str(p.relative_to(d)), *x) for x in r]
    pick = sorted(rnd.sample(al, 50)); print(name, d.name, 'files', len(fs), 'functions', len(al), 'unbalanced', bad[:8], len(bad))
    for k, (f, n, a, b) in enumerate(pick, 1):
        i = f'{name[0]}{k:02d}'; rows.append((i, d.name, f, n, a, b)); txt = '\n'.join((d / f).read_text(errors='replace').split('\n')[a - 1:b])
        (O / 'functions' / f'{i}.c').write_text(f'/* {i} {d.name} {f}:{a}-{b} {n} */\n{txt}\n')
SAFE = {119, 120, 121, 122, 124, 125, 126, 127, 131, 170, 193, 787, 788, 805, 415, 416, 590, 761, 763, 825, 400, 401, 770, 771, 772, 775, 456, 457, 824, 908, 909, 190, 191, 194, 195, 197, 680, 681, 476}
vs = sorted((x for x in json.loads(VJ.read_text()) if int(x['database_specific']['CWE']['id'][4:]) in SAFE), key=lambda x: x['aliases'][0])
(O / 'functions.tsv').write_text('id\t版\tファイル\t関数\t始\t終\n' + ''.join('\t'.join(map(str, r)) + '\n' for r in rows))
def fix(x): return next((e['fixed'] for r in x['affected'][0]['ranges'] if r['type'] == 'GIT' for e in r['events'] if 'fixed' in e), '')
(O / 'vulns.tsv').write_text('id\t最後の影響版\t修正commit\t公開文\n' + ''.join('\t'.join([x['aliases'][0], x['database_specific']['last_affected'], fix(x), x['database_specific']['www']]) + '\n' for x in vs))
print(len(rows), 'functions;', len(vs), 'vulns')
