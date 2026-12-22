"""Rewrite one IF at a time. For each IF whose rewrite alone stops the program, say which
smaller change already stops it. usage: persite.py COMPILER LIST OUTDIR"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ladder import *
HOW = ('block', 'call', 'boolif', 'inline', 'match', 'retest', 'assert')
def shape(t, st):
    """is this IF the whole body of a loop"""
    return bool(re.search(r"\bloop\s*\([^{}]*\)\s*\{\s*$", t[:st]))
def one(l):
    p = l.split()[1]; t = open(p).read(); tag = re.sub(r"\W", "_", p.split('tests/')[-1])[:-3]; r = []
    for k, S in enumerate(sites(t)):
        x = {h: run(form(t, h, {k})[0], tag + '.s') for h in HOW}
        if x['match'][0] != 'ok': r.append(dict(site=k, loop=shape(t, S[0]), cond=t[S[1]:S[2]], **x))
    return dict(path=p, whole=l.split('[', 1)[1].split(']')[0], n=len(sites(t)), sites=r)
def cls(s):
    if s['block'][0] != 'ok': return 'syntax-form'
    if s['boolif'][0] != 'ok' or s['call'][0] != 'ok':
        return 'condition-value' if s['retest'][0] == 'ok' or s['assert'][0] == 'ok' else 'condition-value+' + s['retest'][1]
    return 'match-only'
if __name__ == '__main__':
    L = [l for l in open(LIST) if l.startswith('RIGHT-FAILS') and 'p2422/helper.nl' not in l]
    with cf.ThreadPoolExecutor(4) as ex: R = list(ex.map(one, L))
    json.dump(R, open(OUT + '.sites.json', 'w'), indent=0); C = collections.Counter
    print('sites', C((cls(s), s['loop'], s['match'][1], s['block'][1], s['retest'][1]) for r in R for s in r['sites']).most_common())
    print('programs', C(tuple(sorted({cls(s) for s in r['sites']})) for r in R).most_common())
    print('whole x class', C((r['whole'], tuple(sorted({cls(s) for s in r['sites']}))) for r in R).most_common())
