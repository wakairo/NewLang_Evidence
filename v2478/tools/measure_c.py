"""C側の検出。python3 -I measure_c.py ROOT FAULTS OUT.tsv
正しい3版と誤り入りの全版を、警告・静的解析・サニタイザで測る。誤りの実行は自分で作った小さいプログラムだけ。"""
import concurrent.futures as cf, os, pathlib, re, subprocess, sys, tempfile
R, F, OUT = map(pathlib.Path, sys.argv[1:])
V = {f'direct.{v}': R / 'c' / v for v in ('base', 'ch1', 'ch2')} | {f'factored.{v}': R / 'c' / v for v in ('base', 'ch1', 'ch2')}
V |= {d.name: d for d in sorted((F / 'c').iterdir())}
FAIL = R / 'tools/fail_nth.c'
W = ['-std=c17', '-Wall', '-Wextra']
def run(cmd, env=None):
    r = subprocess.run(list(map(str, cmd)), capture_output=True, text=True, timeout=100, env=env); return r.returncode, r.stderr + r.stdout
def names(text, pat): return ','.join(dict.fromkeys(re.findall(pat, text))) or '-'
def one(item):
    name, d = item; direct = name.startswith('direct'); res = {}
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); inc = ['-I', d, '-I', R / 'c/base']
        srcs = []
        # check.h は "../check.h" で読むので、写しを1段下に置く
        (t / 'check.h').write_text((R / 'c/check.h').read_text()); w = t / 'v'; w.mkdir()
        for p in (['direct.c'] if direct else ['list.h', 'list.c', 'client.c']): (w / p).write_text((d / p).read_text())
        if direct: whole, parts = [w / 'direct.c'], []
        else:
            (w / 'all.c').write_text('#include "list.c"\n#include "client.c"\n'); whole, parts = [w / 'all.c'], [w / 'list.c', w / 'client.c']
        G = r'\[-W([\w=+-]+)\]'
        def gcc(files, *o): return names(''.join(run(['gcc-14', *W, *o, '-c', f, '-o', '/dev/null'])[1] for f in files), G)
        def clang(files, *o): return names(''.join(run(['clang', '--analyze', '-Xclang', '-analyzer-output=text', '-std=c17', *o, f, '-o', '/dev/null'])[1] for f in files), r'warning: .*?\[([\w.,-]+)\]')
        MODES = ([], ['-DCHECK_CONTINUE'])
        WIDE = ['--param=analyzer-bb-explosion-factor=200', '--param=analyzer-max-enodes-per-program-point=200', '--param=analyzer-max-recursion-depth=4']
        def join(xs): return ','.join(dict.fromkeys(y for x in xs for y in x.split(',') if y != '-')) or '-'
        res['警告'] = join(gcc(whole, o, *m) for o in ('-O0', '-O2') for m in MODES)
        A = [(o, *m, *w) for o in ('-O0', '-O2') for m in MODES for w in ([], WIDE)]
        res['fanalyzer 1TU'] = join(gcc(whole, '-fanalyzer', *a) for a in A)
        res['fanalyzer 別TU'] = join(gcc(parts, '-fanalyzer', *a) for a in A) if parts else ''
        res['clang 1TU'] = join(clang(whole, *m) for m in MODES); res['clang 別TU'] = join(clang(parts, *m) for m in MODES) if parts else ''
        for key, D in (('実行 停止', []), ('実行 続行', ['-DCHECK_CONTINUE'])):
            got = {}
            for O in ('-O0', '-O1', '-O2'):
                x = t / 'x'; rc, e = run(['gcc-14', *W, '-g', O, '-fsanitize=address,undefined', '-fno-sanitize-recover=undefined', *D, *(whole if direct else parts), FAIL, '-Wl,--wrap=malloc', '-o', x])
                assert rc == 0, e
                for n in range(4):
                    rc, e = run([x], dict(os.environ, FAIL_AT=str(n), ASAN_OPTIONS='detect_leaks=1'))
                    k = ['leak' if 'LeakSanitizer' in e else ''] + ['double-free' if a.startswith('att') else a for a in re.findall(r'AddressSanitizer: (attempting double-free|[\w-]+)', e)] + (['ubsan'] if 'runtime error' in e else []) + (['check'] if 'CHECK-FAILED' in e else [])
                    k = '+'.join(dict.fromkeys(z for z in k if z)) or (f'rc{rc}' if rc else '')
                    if k: got.setdefault(f'{n}:{k}', []).append(O[1:])
            res[key] = ' '.join(f'{k}[{",".join(v)}]' for k, v in got.items()) or '-'
    return name, res
with cf.ThreadPoolExecutor(4) as ex: rows = list(ex.map(one, V.items()))
cols = list(rows[0][1]); txt = '\t'.join(['版', *cols]) + '\n' + ''.join('\t'.join([n, *(r[c] for c in cols)]) + '\n' for n, r in rows)
OUT.write_text(txt); print(txt)
