"""C版と壊れた変種を全例で実行し、解析もかける。python3 -I check.py ROOT FAULT_DIR OUT.tsv"""
import concurrent.futures as cf, json, os, pathlib, re, subprocess, sys, tempfile, time
R, F, OUT = map(pathlib.Path, sys.argv[1:])
CASES = {k: [json.loads(l) for l in open(R / f'cases-{k}.jsonl')] for k in ('core', 'ext', 'change1', 'change2', 'change3')}
def sh(c, **k): return subprocess.run(list(map(str, c)), capture_output=True, text=True, timeout=60, **k)
def bounded(c, t, **k):
    """壊れた版は循環を歩き続けることがあるので、CPU時間と出力の大きさを区切る。"""
    with open(t / 'o', 'w+') as o, open(t / 'e', 'w+') as e:
        r = subprocess.run(['prlimit', '--cpu=1', f'--fsize={1 << 20}', *map(str, c)], stdout=o, stderr=e, text=True, timeout=60, **k); o.seek(0); e.seek(0); return r.returncode, o.read(), e.read()
def text(c): return '\n'.join(o[0] + ' ' + o[1:] for o in c['ops']) + '\n'
def one(job):
    began = time.time(); name, d, kind = job; src = [d / 'list2.c', d / 'app2.c'] if kind == 'ext' else [d / 'list.c', d / 'app.c']
    W = ['-std=c17', '-Wall', '-Wextra', '-I', d]; r = {}
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); wrap = [R / 'c/trace.c', '-Wl,--wrap=malloc,--wrap=free']
        ok = name.startswith('正')
        for O_ in ('-O0', '-O2') if ok else ('-O0',):
            b = sh(['gcc-14', *W, *(['-Wpedantic', '-Werror'] if ok else []), O_, *src, *wrap, '-o', t / 'x']); assert b.returncode == 0, b.stderr
            if ok:
                for c in CASES[kind]:
                    p = sh([t / 'x'], input=text(c), env=dict(os.environ, FAIL=','.join(map(str, c['fail']))))
                    assert p.returncode == 0 and p.stdout.splitlines() == c['out'] and p.stderr.split() == c['trace'], (name, c['name'], p)
        b = sh(['gcc-14', *W, '-g', '-O0', '-fsanitize=address,undefined', '-fno-sanitize-recover=undefined', '-DFAIL_ONLY', *src, *wrap, '-o', t / 's']); assert b.returncode == 0, b.stderr
        kinds, hits, wrong = {}, 0, 0
        for c in CASES[kind]:
            if c['name'] == 'many' and not ok: continue
            rc, o, e = bounded([t / 's'], t, input=text(c), env=dict(os.environ, FAIL=','.join(map(str, c['fail'])), ASAN_OPTIONS='detect_leaks=1:symbolize=0'))
            k = re.findall(r'ERROR: AddressSanitizer: (attempting double-free|[\w-]+)', e) or (['leak'] if 'LeakSanitizer' in e else []) or (['ubsan'] if 'runtime error' in e else []) or (['assert'] if 'Assertion' in e else []) or (['終わらない'] if rc < 0 else [])
            if k: hits += 1; kinds.setdefault(k[0].replace('attempting ', ''), c['name'])
            elif o.splitlines() != c['out']: wrong += 1
        r['実行時に止まった例'] = str(hits); r['出力だけが違う例'] = str(wrong); r['種類と最初の例'] = ' '.join(f'{k}:{v}' for k, v in kinds.items()) or '-'
        G = lambda e: set(re.findall(r'\[-W(analyzer-[\w-]+|use-after-free)\]', e))
        (t / 'all.c').write_text('\n'.join(f'#include "{s}"' for s in src))
        one_, sep = set(), set()
        for O_ in ('-O0', '-O2'):
            for N in ([], ['-DNDEBUG']):
                one_ |= G(sh(['gcc-14', *W, *N, O_, '-fanalyzer', '-c', t / 'all.c', '-o', '/dev/null']).stderr)
                for s in src: sep |= G(sh(['gcc-14', *W, *N, O_, '-fanalyzer', '-c', s, '-o', '/dev/null']).stderr)
        r['fanalyzer 1TU'] = ','.join(sorted(one_)) or '-'; r['fanalyzer 別TU'] = ','.join(sorted(sep)) or '-'
        r['clang 1TU'] = ','.join(sorted(set(re.findall(r'warning: .*\[([\w.]+)\]', sh(['clang', '--analyze', '-std=c17', '-I', d, t / 'all.c', '-o', '/dev/null'], cwd=t).stderr)))) or '-'
    r['秒'] = f'{time.time() - began:.0f}'; return name, r
J = [('正 core', R / 'c', 'core'), ('正 ext', R / 'c', 'ext')] + [(f'正 {k}', R / 'changes' / k, k) for k in ('change1', 'change2', 'change3')] + [(d.name, d, 'ext' if d.name[0] == 'X' else 'core') for d in sorted(F.iterdir())]
with cf.ThreadPoolExecutor(5) as ex: rows = list(ex.map(one, J))
cols = list(rows[0][1]); s = '\t'.join(['版', *cols]) + '\n' + ''.join('\t'.join([n, *(r[c] for c in cols)]) + '\n' for n, r in rows); OUT.write_text(s); print(s)
