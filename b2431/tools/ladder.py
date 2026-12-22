"""For every program that passes with IF and stops after the mechanical IF->MATCH rewrite,
find the smallest change that makes the MATCH form pass again. usage: ladder.py COMPILER LIST OUTDIR
LIST holds `RIGHT-FAILS path rewritten diagnostic` lines of difftest.py."""
import collections, concurrent.futures as cf, json, os, re, subprocess as s, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rewrite import match_brace
N, LIST, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
SIDE = "\nsum NlSide { NlYes, NlNo }\nfn nl_side(c: bool) -> NlSide { if (c) { NlSide::NlYes } else { NlSide::NlNo } }\nfn nl_same(c: bool) -> bool { c }\n"
def sites(t):
    """every `if (cond) {A} else {B}`, outermost first"""
    r = []
    for m in re.finditer(r"\bif\s*\(", t):
        d, i = 1, m.end()
        while d: d += {'(': 1, ')': -1}.get(t[i], 0); i += 1
        a = re.compile(r"\s*\{").match(t, i)
        if not a: continue
        a = a.end() - 1; ae = match_brace(t, a)
        e = re.compile(r"\s*else\s*\{").match(t, ae + 1)
        if not e: continue
        b = e.end() - 1; r.append((m.start(), m.end(), i - 1, a, ae, b, match_brace(t, b)))
    return r
def split_logic(c):
    """top-level || then && split of a condition"""
    for op in ('||', '&&'):
        d, k, parts = 0, 0, []
        for i in range(len(c)):
            d += {'(': 1, ')': -1, '{': 1, '}': -1}.get(c[i], 0)
            if not d and c[i:i+2] == op and (not i or c[i-1] != op[0]): parts.append(c[k:i]); k = i + 2
        if parts: return op, parts + [c[k:]]
    return None, [c]
def neg(c):
    c = c.strip()
    while c.startswith('(') and c.endswith(')'):
        d = 0
        for i, ch in enumerate(c):
            d += {'(': 1, ')': -1}.get(ch, 0)
            if not d: break
        if i != len(c) - 1: break
        c = c[1:-1].strip()
    op, p = split_logic(c)
    if op:
        q = [neg(x) for x in p]
        return None if None in q else (' && ' if op == '||' else ' || ').join(q)
    d = 0; hits = []
    for m in re.finditer(r"[(){}]|==|!=|<=|>=|<|>", c):
        x = m[0]
        if x in '({': d += 1
        elif x in ')}': d -= 1
        elif not d: hits.append(m)
    if len(hits) != 1: return None
    m = hits[0]; f = {'==': '!=', '!=': '==', '<=': '>', '>=': '<', '<': '>=', '>': '<='}[m[0]]
    return c[:m.start()] + f + c[m.end():]
def form(t, how, only=None):
    """rewrite the chosen sites, innermost (last) first"""
    S = sites(t); n = len(S); bad = False
    def rec(lo, hi):
        nonlocal bad
        out, p = '', lo
        for k, (st, c0, c1, a, ae, b, be) in enumerate(S):
            if st < p or be >= hi: continue
            out += t[p:st]; c = t[c0:c1]; A, B = rec(a + 1, ae), rec(b + 1, be); p = be + 1
            h = how if only is None or k in only else 'if'
            if h == 'if': out += f"if ({c}) {{{A}}} else {{{B}}}"
            elif h == 'call': out += f"if (nl_same({c})) {{{A}}} else {{{B}}}"
            elif h == 'boolif': out += f"if (if ({c}) {{ true }} else {{ false }}) {{{A}}} else {{{B}}}"
            elif h == 'block': out += f"if ({{ let nl_c = {c}; nl_c }}) {{{A}}} else {{{B}}}"
            elif h == 'retest': out += f"match nl_side({c}) {{ NlYes => {{ if ({c}) {{{A}}} else {{{B}}} }}, NlNo => {{ if ({c}) {{{A}}} else {{{B}}} }}, }}"
            elif h == 'match': out += f"match nl_side({c}) {{ NlYes => {{{A}}}, NlNo => {{{B}}}, }}"
            elif h == 'inline': out += f"match if ({c}) {{ NlSide::NlYes }} else {{ NlSide::NlNo }} {{ NlYes => {{{A}}}, NlNo => {{{B}}}, }}"
            elif h == 'assert':
                q = neg(c)
                if q is None: bad = True; q = c
                out += f"match nl_side({c}) {{ NlYes => {{ assert({c}); {A}}}, NlNo => {{ assert({q}); {B}}}, }}"
        return out + t[p:hi]
    r = rec(0, len(t)) + SIDE
    return (None if bad else r), n
def run(t, tag):
    if t is None: return 'n/a', '', ''
    f = f"{OUT}/{tag}.nl"; open(f, 'w').write(t)
    r = s.run([N, '--check', f], capture_output=True, text=True); layer = 'CHECK'
    if not r.returncode: r = s.run([N, f], capture_output=True, text=True); layer = 'C17'
    if not r.returncode: return 'ok', '', ''
    m = re.search(r":(\d+):(\d+)-[^\n]*error\((\w+)\)\[([\w-]+)\]", r.stderr) or re.search(r"()()error\((\w+)\)\[([\w-]+)\]", r.stderr)
    return layer, f"{m[3]}:{m[4]}" if m else r.stderr[-90:], (m[1] + ':' + m[2]) if m else ''
def where(t, pos):
    """innermost match arm that holds the diagnostic, or after which rewritten match"""
    if not pos or pos == ':': return '-'
    l, c = map(int, pos.split(':')); off = sum(len(x) + 1 for x in t.split('\n')[:l-1]) + c - 1
    arm = None
    for m in re.finditer(r"\bNl(Yes|No)\s*=>\s*\{", t):
        e = match_brace(t, m.end() - 1)
        if m.end() <= off < e: arm = m[1]
    return 'arm' + arm if arm else 'outside'
def one(l):
    p = l.split()[1]; t = open(p).read(); tag = re.sub(r"\W", "_", p.split('tests/')[-1])[:-3]
    r = {'path': p, 'diag': l.split('error', 1)[1].strip()[:80]}
    for h in ('match', 'block', 'inline', 'call', 'boolif', 'assert', 'retest'):
        x, n = form(t, h); r[h] = run(x, tag + '.' + h)
        if h == 'match': r['where'] = where(x, r[h][2])
    r['sites'] = n; r['single'] = []
    for k in range(n):
        x, _ = form(t, 'match', {k}); y = run(x, tag + '.one')
        if y[0] != 'ok': r['single'].append((k, y[0], y[1], where(x, y[2])))
    r['kinds'] = [bool(re.search(r"\b(loop|loan_\w+)\b", t)), 'return' in t]
    return r
if __name__ == '__main__':
    L = [l for l in open(LIST) if l.startswith('RIGHT-FAILS') and 'p2422/helper.nl' not in l]
    with cf.ThreadPoolExecutor(4) as ex: R = list(ex.map(one, L))
    json.dump(R, open(OUT + '.json', 'w'), indent=0)
    C = collections.Counter
    print(len(R)); print('where', C(r['where'] for r in R)); print('diag', C(r['match'][:2] for r in R))
    for h in ('block', 'inline', 'call', 'boolif', 'assert', 'retest'): print(h, C(r[h][0] for r in R))
    print('combo', *sorted(C(tuple(r[h][0] for h in ('block', 'inline', 'call', 'boolif', 'assert', 'retest')) + (r['where'],) for r in R).items(), key=lambda x: -x[1]), sep='\n ')
    print('single empty', sum(not r['single'] for r in R))
