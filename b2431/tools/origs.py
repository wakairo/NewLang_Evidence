"""Original (IF) programs of a list, on a given compiler. usage: origs.py COMPILER LIST"""
import collections, concurrent.futures as cf, re, subprocess as s, sys
def go(p):
    r = s.run([sys.argv[1], '--check', p], capture_output=True, text=True); l = 'CHECK'
    if not r.returncode: r = s.run([sys.argv[1], p], capture_output=True, text=True); l = 'C17'
    return 'ok' if not r.returncode else l + ' ' + (re.search(r'\[([\w-]+)\]', r.stderr) or [0, r.stderr[-60:]])[1]
P = sorted({l.split()[1] for l in open(sys.argv[2]) if l.startswith('RIGHT-FAILS')})
with cf.ThreadPoolExecutor(4) as ex: R = list(ex.map(go, P))
C = collections.Counter; print(len(P), C(R)); print(C((r, p.split('/')[1]) for r, p in zip(R, P)).most_common(60))
