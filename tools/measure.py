"""measure.py NEWLANGC SOURCE_ROOT OUT [--no-neg]
1本ずつ --check と C の書出しの時間と最大メモリを測り、その後で受理した物を組み立てて動かす。結果は OUT/result.json。"""
import json, os, pathlib, re, resource, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
newlangc, root, out = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(), pathlib.Path(sys.argv[3]).resolve()
frozen = pathlib.Path(__file__).resolve().parent.parent
out.mkdir(parents=True, exist_ok=True)
LIMIT = 300

def timed(cmd):
    t = time.monotonic()
    log = out / 'last.txt'
    with open(log, 'wb') as f:
        p = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=out)
        while True:
            pid, status, ru = os.wait4(p.pid, os.WNOHANG)
            if pid: break
            if time.monotonic() - t > LIMIT: p.kill(); _, status, ru = os.wait4(p.pid, 0); break
            time.sleep(0.002)
    p.returncode = 0
    return {'exit': os.waitstatus_to_exitcode(status), 'seconds': round(time.monotonic() - t, 3), 'mb': round(ru.ru_maxrss / 1024, 1), 'text': log.read_text(errors='replace').replace(str(out) + '/', '')}

expected = {r.split('\t')[0]: r.split('\t') for r in (frozen / 'expected_positive.tsv').read_text().splitlines()[1:]}
result = {'pos': {}, 'neg': {}}
for group in ['pos'] + ([] if '--no-neg' in sys.argv else ['neg']):
    for path in sorted((root / group).glob('*.pank')):
        name = path.stem
        src = out / f'{name}.nl'; src.write_bytes(path.read_bytes())
        base = name if group == 'pos' else next(l.split('\t')[1] for l in (frozen / 'expected_negative.tsv').read_text().splitlines() if l.startswith(name + '\t'))
        r = {'base': base, 'check': timed([newlangc, '--check', src.name])}
        library = expected[base][1] == 'C'
        ext = frozen / 'drv' / f'{base}_ext.h'
        r['emit'] = timed([newlangc, '--emit-c-library', f'{name}_out', src.name] + (['--c-header', str(ext)] if ext.exists() else [])
                          if library else [newlangc, '--emit-c17-to', f'{name}.c', src.name])
        result[group][name] = r

WRAP = '-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=aligned_alloc,--wrap=free'
def build(job):
    name, base, tag, cc, flags = job
    files = [str(p) for p in out.glob(f'{name}_out*.c')] if expected[base][1] == 'C' else [str(out / f'{name}.c')]
    exe = out / f'{name}.{tag}'
    cmd = [cc, '-std=c17', *flags, '-I', str(frozen / 'rt'), '-I', str(frozen / 'drv'), '-I', str(out), f'-DPANK_HEADER="{name}_out.h"', *files]
    if expected[base][1] == 'C': cmd.append(str(frozen / 'drv' / f'{base}.c'))
    c = subprocess.run(cmd + [str(frozen / 'rt' / 'count.c'), WRAP, '-o', str(exe)], capture_output=True, text=True)
    r = {'build': c.returncode, 'build_text': c.stderr[:1500]}
    if c.returncode == 0:
        counts = out / f'{name}.{tag}.counts'
        try:
            e = subprocess.run([str(exe)], capture_output=True, text=True, timeout=120, env={**os.environ, 'R19_COUNTS': str(counts), 'ASAN_OPTIONS': 'detect_leaks=1'})
            r.update(run=e.returncode, run_text=(e.stdout + e.stderr)[:1500], counts=counts.read_text().split() if counts.exists() else None)
        except subprocess.TimeoutExpired: r.update(run='timeout')
    return name, tag, r
KINDS = [('gcc', 'gcc-14', ['-O2']), ('clang', 'clang', ['-O2']),
         ('gcc-san', 'gcc-14', ['-O1', '-g', '-fsanitize=address,undefined', '-fno-sanitize-recover=all']),
         ('clang-san', 'clang', ['-O1', '-g', '-fsanitize=address,undefined', '-fno-sanitize-recover=all'])]
jobs = [(n, r['base'], *k) for g in result.values() for n, r in g.items() if r['check']['exit'] == 0 and r['emit']['exit'] == 0 for k in KINDS]
with ThreadPoolExecutor(4) as pool:
    for name, tag, r in pool.map(build, jobs): result['pos' if name in result['pos'] else 'neg'][name].setdefault('runs', {})[tag] = r
for name, r in result['pos'].items():
    want = expected[name][2]
    r['ok'] = bool(r.get('runs')) and all(x.get('run') == 0 and x.get('counts') == [want, want] for x in r['runs'].values())
def every(item):
    name, r = item
    p = subprocess.run([newlangc, '--check', '--errors=some', f'{name}.nl'], cwd=out, capture_output=True, text=True, timeout=LIMIT)
    r['some'] = p.stdout + p.stderr
with ThreadPoolExecutor(3) as pool:
    list(pool.map(every, [i for g in result.values() for i in g.items() if i[1]['check']['exit'] != 0]))
(out / 'result.json').write_text(json.dumps(result, ensure_ascii=False, indent=1))
print('正しい例', len(result['pos']), '検査を通った', sum(r['check']['exit'] == 0 for r in result['pos'].values()), '通った', sum(r['ok'] for r in result['pos'].values()))
