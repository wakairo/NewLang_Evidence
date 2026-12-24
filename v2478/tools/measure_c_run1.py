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
        def clang(files): return names(''.join(run(['clang', '--analyze', '-Xclang', '-analyzer-output=text', '-std=c17', f, '-o', '/dev/null'])[1] for f in files), r'warning: .*?\[([\w.,-]+)\]')
        res['warn'] = gcc(whole, '-O0') + ' / ' + gcc(whole, '-O2')
        res['fanalyzer 1TU O0'] = gcc(whole, '-O0', '-fanalyzer'); res['fanalyzer 1TU O2'] = gcc(whole, '-O2', '-fanalyzer')
        res['fanalyzer 別TU O0'] = gcc(parts, '-O0', '-fanalyzer') if parts else ''; res['clang 1TU'] = clang(whole); res['clang 別TU'] = clang(parts) if parts else ''
        for key, D in (('実行 assertで停止', []), ('実行 続行', ['-DCHECK_CONTINUE'])):
            x = t / 'x'; rc, e = run(['gcc-14', *W, '-g', '-O1', '-fsanitize=address,undefined', '-fno-sanitize-recover=undefined', *D, *(whole if direct else parts), FAIL, '-Wl,--wrap=malloc', '-o', x])
            assert rc == 0, e
            got = []
            for n in range(4):
                rc, e = run([x], dict(os.environ, FAIL_AT=str(n), ASAN_OPTIONS='detect_leaks=1'))
                k = names(e, r'ERROR: (?:Address|Leak)Sanitizer: ([\w-]+)|runtime error: ([\w ]+)') if False else ','.join(dict.fromkeys(a or 'ubsan' for a in re.findall(r'ERROR: (?:Address|Leak)Sanitizer: (attempting double-free|[\w-]+)|runtime error', e)))
                c = 'check' if 'CHECK-FAILED' in e else ''
                if k or c or rc: got.append(f'{n}:' + '+'.join(z for z in (c, k) if z) + ('' if k or c else f'rc{rc}'))
            res[key] = ' '.join(got) or '-'
    return name, res
with cf.ThreadPoolExecutor(4) as ex: rows = list(ex.map(one, V.items()))
cols = list(rows[0][1]); txt = '\t'.join(['版', *cols]) + '\n' + ''.join('\t'.join([n, *(r[c] for c in cols)]) + '\n' for n, r in rows)
OUT.write_text(txt); print(txt)
