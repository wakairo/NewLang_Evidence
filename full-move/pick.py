"""Pick the version to move, from numbers only (no source or commit text is printed).
Usage: pick.py DIR_OF_CLONES. The base is the parent of the eighth change from the
end, so that at least eight changes come after it. External functions are the
undefined symbols of the library objects of the base (gcc -O0)."""
import os, subprocess, sys, tempfile
sys.argv, D = [sys.argv[0], '/nonexistent'], sys.argv[1]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rate.py')).read().split('\nfor n, files')[0]
exec(src)
for n in ['inih', 'picohttpparser', 'minmea']:
    d, files = f'{D}/{n}', LIB[n]
    def changes(r): return [c for c in git(d, 'log', '--no-merges', '--format=%H', r, '--', *files).split() if code(d, c, files) != code(d, c + '^', files)]
    base = git(d, 'rev-parse', changes('HEAD')[7] + '^').strip()
    after = changes(f'{base}..HEAD')
    with tempfile.TemporaryDirectory() as w:
        for f in files: open(f'{w}/{f}', 'w', encoding='latin1').write(git(d, 'show', f'{base}:{f}'))
        r = subprocess.run(f'cd {w} && gcc -std=gnu17 -O0 -w -c {files[0]} -o o.o && nm -u o.o', shell=True, capture_output=True, text=True)
        ext = [l.split()[-1] for l in r.stdout.splitlines()]
        print(f"{n}: base {base} {git(d,'log','-1','--format=%ad','--date=short',base).strip()}, {len(after)} changes after, {len(code(d,base,files))} code characters, {len(ext)} external: {' '.join(ext)} {r.stderr[:200]}")
