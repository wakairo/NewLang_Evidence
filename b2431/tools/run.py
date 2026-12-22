"""CHECK, C17 and strict native (O0, O2) for each input. usage: run.py COMPILER FILES..."""
import concurrent.futures as cf, os, re, subprocess as s, sys, tempfile
N = sys.argv[1]
def one(f):
    n = os.path.basename(f)[:-3]
    r = s.run([N, '--check', f], capture_output=True, text=True)
    if r.returncode:
        m = re.search(r'(\d+:\d+)?[^\n]*error\((\w+)\)\[([\w-]+)\]', r.stderr + r.stdout)
        return n, 'CHECK', m[3] if m else str(r.returncode)
    r = s.run([N, f], capture_output=True, text=True)
    if r.returncode:
        m = re.search(r'\[([\w-]+)\]', r.stderr)
        return n, 'C17', m[1] if m else str(r.returncode)
    out = []
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.c', 'w').write(r.stdout)
        for o in ('-O0', '-O2'):
            g = s.run(['gcc-13', '-std=c17', '-Wall', '-Wextra', '-Wpedantic', '-Werror', o, d + '/a.c', '-o', d + '/a'], capture_output=True)
            out.append('CC' if g.returncode else str(s.run([d + '/a']).returncode))
    return n, 'native', ' '.join(out)
with cf.ThreadPoolExecutor(4) as p:
    for r in p.map(one, sys.argv[2:]): print('%-34s %-7s %s' % r)
