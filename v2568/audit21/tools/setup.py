"""32の作業場所を作る。python3 setup.py ROOT"""
import json, pathlib, random, re, shutil, subprocess, sys, importlib.util
sys.dont_write_bytecode = True
H = pathlib.Path('/home/user/a21'); ROOT = pathlib.Path(sys.argv[1]); D = pathlib.Path('/home/user/ev-lutf40/v2568/d')
J = json.loads((H / 'h/requests.json').read_text()); KEYS = [r + g for r in '1234' for g in 'gb']
ARMS = [('c', 'read'), ('pank', 'read'), ('pank', 'use'), ('c', 'use')]  # ①②③④
sys.path.insert(0, str(H)); T = (H / 'h/TASK.md').read_text(); P = json.loads((H / 'h/parts.json').read_text())
exec((H / 'truth.py').read_text().rsplit('main(*sys.argv[1:])', 1)[0].replace('Path(__file__).resolve().parent', "Path('/home/user/a21')").replace('ins = special', 'return m; ins = special'), G := {})
def model(k): return G['main']('c', k)
def L(t): return ''.join(x.strip() + '\n' for x in t.split('/')).encode()
def run():
    ids = [f'k{i:02}' for i in range(1, 33)]; random.Random('a21 order').shuffle(ids)
    ROOT.mkdir(); (ROOT / 'log').mkdir(); (ROOT / '.store').mkdir(); key = {}
    shutil.copy(H / 'h/bench.py', ROOT); shutil.copy(D / 'drive.c', ROOT); shutil.copy(G['PANKC'], ROOT / 'newlangc')
    for lang, how in ARMS:
        for k in KEYS:
            i = ids.pop(0); key[i] = {'arm': {'cread': 1, 'pankread': 2, 'pankuse': 3, 'cuse': 4}[lang + how], 'change': k}
            W, S = ROOT / i, ROOT / '.store' / i; W.mkdir(); (S / 'new').mkdir(parents=True); (S / 'base').mkdir()
            f = 'depot.nl' if lang == 'pank' else 'depot.c'; src = 'plain.c' if (lang, how) == ('c', 'read') else f
            for a, b in ((k, 'new'), ('base', 'base')):
                shutil.copy(H / lang / a / src, S / b / f); [shutil.copy(H / lang / a / x, S / b) for x in ('run.h', 'BUILD')]
            (S / 'meta.json').write_text(json.dumps({'lang': lang, 'arm': how, 'off': k[0] == '4'}))
            m = model(k); ex = [(t.decode(), m.run(0, t, 1 << 30)[1].decode()) for _, t in m.public(0) if m.run(0, t, 1 << 30)[0] == 0] + [(L(t).decode(), m.run(0, L(t), 1 << 30)[1].decode()) for t in J['X'][k[0]]]
            (S / 'examples.json').write_text(json.dumps(ex))
            df = ''.join(subprocess.run(['diff', '-u', '-F', r'^\(export(c) \)\?fn \|^static .*(\|^int run' , f'base/{x}', f'new/{x}'], cwd=S, capture_output=True, text=True).stdout for x in (f, 'run.h', 'BUILD'))
            (W / 'change.diff').write_text(re.sub(r'(?m)^((?:---|\+\+\+) \S+)\t.*$', r'\1', df))
            for x in ('run.h', 'BUILD'): shutil.copy(S / 'new' / x, W)
            shutil.copy('/home/user/l21/c/REQUIREMENTS.md', W); shutil.copy('/home/user/l21/c/LEVEL1.md', W)
            q = J['R'][k[0]]; (W / 'REQUEST.md').write_text((q if isinstance(q, str) else q[lang]) + '\n')
            if lang == 'pank': shutil.copy(D / 'GUIDE.md', W)
            if how == 'use': shutil.copy(H / 'assur' / f'{lang}-{k}.txt', W / 'ASSURANCE.txt')
            if lang == 'c': shutil.copy(H / 'assur' / f'tools-{k}.{"plain" if how == "read" else "depot"}.txt', W / 'TOOLS.txt')
            for v in ('list', 'show', 'find', 'try', 'answer', 'fix'):
                (W / v).write_text(f'#!/bin/bash\ncd {W}; exec python3 {ROOT}/bench.py {i} {v} "$@"\n'); (W / v).chmod(0o755)
            t = T
            for a, b in {**P[lang], **P[lang + how], 'DIR': str(W)}.items(): t = t.replace('{' + a + '}', b)
            assert '{' not in t.replace('{ }', ''), re.findall(r'\{\w+', t); (W / 'TASK.md').write_text(t)
    (H / 'h/key.json').write_text(json.dumps(key, indent=0))
    # 組み立ては先に済ませる
    exec((H / 'h/bench.py').read_text().split("ROOT = pathlib")[0], B := {})
    done = {}
    for i, v in key.items():
        S = ROOT / '.store' / i; meta = json.loads((S / 'meta.json').read_text())
        for b, n in (('bin', 'new'), ('bin-base', 'base')):
            q = (meta['lang'], meta['arm'] if meta['lang'] == 'c' else '', v['change'] if n == 'new' else 'base')
            if q not in done:
                (S / b).mkdir(); sys.argv = ['bench.py', i, 'list']; spec = importlib.util.spec_from_file_location('bench', ROOT / 'bench.py'); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
                e = mod.build((S / n / mod.F).read_text(), S / n / 'run.h', meta['off'] and n == 'new', S / b); assert not e, (q, e[:500])
                if n == 'new':
                    bad = [t for t, o in json.loads((S / 'examples.json').read_text()) if f'returned 0, output:\n{o}' != mod.go(S / b, t.encode())]
                    print(i, *q, 'examples that fail:', bad)
                [x.unlink() for x in (S / b).iterdir() if x.name != 'x']; done[q] = S / b
            else: shutil.copytree(done[q], S / b)
run()
