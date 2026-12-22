"""C 側の静的測定。python3 -I measure_c.py C_DIR OUT_DIR。対照はコンパイルだけで、実行しない。
GCC の analyzer は main の終わりの漏れを報告しないため、利用者を main ではない関数の名前にして測る（run1 は main のまま）。"""
import subprocess, sys, pathlib, re, concurrent.futures as cf
c, out = map(pathlib.Path, sys.argv[1:]); out.mkdir(parents=True, exist_ok=True)
BUGS = ['', 'LEAK', 'LEAK_ON_FAILURE', 'DOUBLE_FREE', 'USE_REMOVED', 'FREE_WITHOUT_REMOVE']
WIDE = ['--param=analyzer-bb-explosion-factor=200', '--param=analyzer-max-enodes-per-program-point=200', '--param=analyzer-max-recursion-depth=4']
MODES = {'warn': ['-Wall', '-Wextra'], 'fan': ['-Wall', '-Wextra', '-fanalyzer', '-Wanalyzer-too-complex'], 'fanwide': ['-Wall', '-Wextra', '-fanalyzer', '-Wanalyzer-too-complex', *WIDE]}
jobs = [(f't2_{k}', b) for k in ('original', 'separate', 'factored') for b in BUGS] + [('t2_original_half', ''), ('t2_factored', 'HALF_UNLINK')] + [('t2y', b) for b in BUGS]
jobs += [(p.stem, '') for p in sorted(c.glob('t1*.c'))]
def run(j):
    (f, b), m, o = j
    cmd = ['gcc', '-std=c17', '-' + o, '-c', '-Dmain=use_list', *MODES[m], '-I', str(c / '../shim'), *(['-DBUG_' + b] if b else []), str(c / (f + '.c')), '-o', '/dev/null']
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=100)
    (out / f"{f}{'.' + b.lower() if b else ''}.{m}.{o}.txt").write_text(' '.join(cmd) + '\n' + r.stderr + f'exit={r.returncode}\n')
    return f, b, m, o, ','.join(dict.fromkeys(re.findall(r'\[-W([\w=+-]+)\]', r.stderr))) or ('-' if r.returncode == 0 else 'ERROR')
J = [(j, m, o) for j in jobs for m in MODES for o in ('O0', 'O2')]
with cf.ThreadPoolExecutor(4) as ex: R = list(ex.map(run, J))
T = {}
for f, b, m, o, w in R: T.setdefault((f, b), {})[f'{m}.{o}'] = w
cols = [f'{m}.{o}' for m in MODES for o in ('O0', 'O2')]
txt = '\t'.join(['file', 'bug', *cols]) + '\n' + ''.join('\t'.join([f, b or 'none', *(v[x] for x in cols)]) + '\n' for (f, b), v in T.items())
(out / 'summary.tsv').write_text(txt); print(txt)
