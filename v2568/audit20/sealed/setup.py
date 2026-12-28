import json, pathlib, random, shutil, subprocess, sys
from request20 import R
E_ = pathlib.Path('/home/user/ev-lutf40/v2568'); HERE = pathlib.Path('/home/user/a20')
r = random.Random("a20 split"); S1 = set(r.sample(range(1, 9), 4)); key = {}
plan = []
for s in (1, 2):
    L = list(range(1, 9)); r.shuffle(L); plan.append([f"{k}{'b' if (k in S1) == (s == 1) else 'g'}" for k in L])
ARM = {
 'pank': dict(LANG='Pank, a new language that compiles to C', FILE='shelf.nl', BASE='proved by the compiler', MORE='\n- `GUIDE.md` and `SPEC.md`: the language. Since they were written, one expression may hold several operators in the usual order, `!` works, and `assert` may compute.',
   ANN='', GOAL='which means that the compiler accepts it', ONLY='', TOOLS='`./check X` runs the Pank compiler on `X/shelf.nl` (or `fixed/X`), prints every refusal, and leaves the C in `tmp/`. A program that it accepts has no undefined behaviour in its safe part: every bound, every arithmetic result, every use of memory and every release is proved. `assert(P)` stops the program when P is false.'),
 'formal': dict(LANG='C17 with ACSL contracts', FILE='shelf.c', BASE='proved by `./prove-all`, apart from the use of unwritten values, which was argued', MORE='',
   ANN=' and left the ACSL contracts as they were', GOAL='which means that every line of `./prove-all fixed/X` ends in `ok`', ONLY=', only the annotations',
   TOOLS='`./prove-all X` runs all proofs of level 1 (Frama-C/WP and CBMC, some minutes) on `X/shelf.c` or `fixed/X`; it is a script that you may read, and copy for a changed parameter list of `run`. `frama-c`, `cbmc`, `gcc-14 -fanalyzer` and `clang --analyze` are there too.'),
 'static': dict(LANG='C17', FILE='shelf.c', BASE='by the judgement of the auditor and by the tools below', MORE='', ANN='', GOAL='by your own judgement', ONLY='',
   TOOLS='`./static X` runs gcc -fanalyzer, clang --analyze and clang-tidy on `X/shelf.c` or `fixed/X`. Sanitizers are part of the gate. Do not use Frama-C, CBMC or another prover.')}
T = (HERE / 'audit.md').read_text()
def main():
    root = pathlib.Path(sys.argv[1])
    for arm, a in ARM.items():
        for s in (1, 2):
            D = root / f"{arm}{s}"; (D / 'tmp').mkdir(parents=True); (D / 'fixed').mkdir(); (D / 'base').mkdir()
            f = a['FILE']; src = HERE / ('plain' if arm == 'static' else 'items')
            base = {'pank': E_ / 'same/base/shelf.nl', 'formal': pathlib.Path('/home/user/l1/c/shelf.c'), 'static': HERE / 'plain/base.c'}[arm]
            shutil.copy(base, D / 'base' / f); shutil.copy(E_ / 'same/base/run.h', D / 'base')
            for x in ('same/changes/REQUIREMENTS-0.md', 'same/changes/REQUIREMENTS-1.md', 'audit20/LEVEL1.md') + (('b/GUIDE.md', 'b/SPEC.md') if arm == 'pank' else ()): shutil.copy(E_ / x, D)
            m = {}
            for L, x in zip('ABCDEFGH', plan[s - 1]):
                d = D / L; d.mkdir(); m[L] = x; shutil.copy(src / x / f, d); shutil.copy(HERE / 'items' / x / 'run.h', d)
                (d / 'REQUEST.md').write_text(R[int(x[0])] + '\n')
                (d / 'change.diff').write_text(subprocess.run(['diff', '-u', f'base/{f}', f'{L}/{f}'], cwd=D, capture_output=True, text=True).stdout + subprocess.run(['diff', '-u', 'base/run.h', f'{L}/run.h'], cwd=D, capture_output=True, text=True).stdout)
                (d / 'TOOLS.txt').write_text((HERE / 'mech' / f'{x}.{arm}.txt').read_text())
            key[f"{arm}{s}"] = m
            log = root / 'log' / f'{arm}{s}.jsonl'; log.parent.mkdir(exist_ok=True)
            num = ' '.join(f'{L}) k={x[0]};;' for L, x in m.items())
            W = {'gate': f'x=${{1#fixed/}}; k=$(python3 /home/user/a20/num.py {arm}{s} "$x") || exit 1; PATH=/usr/bin:$PATH python3 {E_}/same/tools/run.py {log} {D}/$1/{f} python3 /home/user/a20/gate20.py $1/{f} $k',
                 'step': f'python3 -c "import json,time,sys;print(json.dumps({{\'at\':time.time(),\'tool\':\'step\',\'name\':sys.argv[1]}}))" "$1" >> {log}; date -u +%H:%M:%S'}
            if arm == 'pank': W['check'] = f'mkdir -p tmp/$1; cp $1/shelf.nl tmp/$1; cd tmp/$1; python3 {E_}/same/tools/run.py {log} shelf.nl /tmp/pank-m19 --errors=some --emit-c-library port shelf.nl'
            if arm == 'formal':
                shutil.copy('/home/user/l1/c/prove-all', D / 'prove-all.sh')
                W['prove-all'] = f'cd $1 && python3 {E_}/same/tools/run.py {log} shelf.c ${{2:-{D}/prove-all.sh}}'
            if arm == 'static': W['static'] = f'python3 {E_}/same/tools/run.py {log} {D}/$1/{f} /home/user/a20/static.sh $1'
            for n, t in W.items(): (D / n).write_text(f'#!/bin/bash\ncd {D}; {t}\n'); (D / n).chmod(0o755)
            t = T
            for k, v in {**a, 'DIR': str(D)}.items(): t = t.replace('{' + k + '}', v)
            assert '{' not in t, t[t.index('{'):][:50]; (D / 'TASK.md').write_text(t)
    (HERE / 'key.json').write_text(json.dumps(key, indent=1))
if __name__ == '__main__': main()
