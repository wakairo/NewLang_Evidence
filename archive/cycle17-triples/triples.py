#!/usr/bin/env python3
"""triples.py NEWLANGC OUT.json [FORMS.py]: every ordered chain of one to three of the seven features (#2570).

arms, division, joins, loops, function boundaries, fields, owners; two forms of each. A chain takes x, whose bound is known from a
test, through its features, and uses the result where the bound is needed: a subtraction (base C) or an element of a span (base S).
right  no operation of it can fail; run with asserts on the answers of the model below
bound  the bound is one too weak, and the model shows an input that fails
zero   (with form d2) the divisor may be 0
leak, twice, after  (with an owner) released never, two times, or read after the release
FORMS.py replaces the forms. Prints the counts; OUT.json has one row for every program."""
import collections
import importlib.util
import itertools
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
NAMES = dict(A='arms', D='division', J='joins', L='loops', F='functions', S='fields', O='owners')
T = [3, 1, 4, 1, 5, 9, 2, 6]
PARAMS = 'k: bool, d: usize, o: Option<usize>, t: span<read,u8>'
# Every form: (feature, text, model). text(v, w, n, rest) gives the statements and the last expression, where rest() gives those of
# the rest of the chain on w, and may add declarations to DECL. model(v, k, d, o) gives (True, w), or (False, the answer).
DECL, WRONG, BOUND = [], [None], ['']


def arm_if(v, w, n, rest): s, e = rest(v); return '', f'if (k) {{ {s} {e} }} else {{ u8(0) }}'
def arm_match(v, w, n, rest): s, e = rest(w); return '', f'match o {{ None => {{ u8(1) }}, Some(g{n}) => {{ if (g{n} <= {v}) {{ let {w} = {v} - g{n}; {s} {e} }} else {{ u8(2) }} }}, }}'


def plain(text):
    def form(v, w, n, rest): s, e = rest(w); return text.format(v=v, w=w, n=n) + ' ' + s, e
    return form


def half(v, w, n, rest):
    s, e = rest(w); return ('' if WRONG[0] == 'zero' else 'assert(d > usize(0)); ') + f'let {w} = {v} / d; {s}', e


def loop_rest(v, w, n, rest):
    s, e = rest(w); return '', f'loop ({w} = {v}) {{ if (k || {w} == usize(0)) {{ {s} let r{n} = {e}; break r{n}; }} else {{ unit }}; continue({w} - usize(1)); }}'


def call_step(v, w, n, rest):
    DECL.append(f'fn step{n}(a: usize) -> usize {{ if (a > usize(0)) {{ a - usize(1) }} else {{ a }} }}'); s, e = rest(w); return f'let {w} = step{n}({v}); {s}', e


def call_rest(v, w, n, rest):
    s, e = rest(w); DECL.append(f'fn rest{n}({w}: usize, {PARAMS}) -> u8 {{ {BOUND[0].format(w)} {s} {e} }}'); return '', f'rest{n}({v}, k, d, o, t)'


def owner(before, after, w_is_new):
    def form(v, w, n, rest):
        s, e = rest(w if w_is_new else v); f = dict(v=v, w=w, n=n); x = WRONG[0]; end = f'release_heap(h{n});'
        read = f'let y{n} = loan_read(h{n}) {{ |q| read(element(array_span(q), usize(0))) }};'
        a = after.format(**f); b = before.format(**f)
        if x == 'leak': a, b = a.replace(end, ''), b.replace(end, '')
        if x == 'twice': a, b = a.replace(end, end + ' ' + end), b.replace(end, end + ' ' + end)
        if x == 'after': a, b = a.replace(end, end + ' ' + read), b.replace(end, end + ' ' + read)
        return '', f'match try_heap_array<usize>(usize(2)) {{ None => {{ u8(3) }}, Some(h{n}) => {{ {b} {s} let r{n} = {e}; {a} r{n} }}, }}'
    return form


FORMS = {
    'a1': ('A', arm_if, lambda v, k, d, o: (True, v) if k else (False, 0)),
    'a2': ('A', arm_match, lambda v, k, d, o: (False, 1) if o is None else (True, v - o) if o <= v else (False, 2)),
    'd1': ('D', plain('let {w} = {v} / usize(2);'), lambda v, k, d, o: (True, v // 2)),
    'd2': ('D', half, lambda v, k, d, o: (True, v // d)),
    'j1': ('J', plain('let {w} = if (k) {{ {v} }} else {{ usize(0) }};'), lambda v, k, d, o: (True, v if k else 0)),
    'j2': ('J', plain('let {w} = if (d < {v}) {{ {v} - d }} else {{ {v} }};'), lambda v, k, d, o: (True, v - d if d < v else v)),
    'l1': ('L', plain('let {w} = loop (i{n} = usize(0)) {{ if (i{n} < {v}) {{ continue(i{n} + usize(1)); }} else {{ break i{n}; }} }};'), lambda v, k, d, o: (True, v)),
    'l2': ('L', loop_rest, lambda v, k, d, o: (True, v if k else 0)),
    'f1': ('F', call_step, lambda v, k, d, o: (True, max(v - 1, 0))),
    'f2': ('F', call_rest, lambda v, k, d, o: (True, v)),
    's1': ('S', plain('let p{n} = P {{ a: {v}, b: d }}; let {w} = p{n}@a;'), lambda v, k, d, o: (True, v)),
    's2': ('S', plain('let p{n} = P {{ a: usize(0), b: d }}; loan_write(p{n}) {{ |q| store(q@a, {v}) }}; let {w} = loan_read(p{n}) {{ |q| read(q@a) }};'), lambda v, k, d, o: (True, v)),
    'o1': ('O', owner('', 'release_heap(h{n});', False), lambda v, k, d, o: (True, v)),
    'o2': ('O', owner('loan_write(h{n}) {{ |q| store(element(array_span(q), usize(1)), {v}) }}; let {w} = loan_read(h{n}) {{ |q| read(element(array_span(q), usize(1))) }}; release_heap(h{n});', '', True), lambda v, k, d, o: (True, v))}
IN = [(x, k, d, o) for x in range(10) for k in (True, False) for d in (1, 2, 3, 9) for o in (None, 0, 1, 7)]
SHOWN = [(0, True, 1, 0), (1, True, 2, 1), (7, True, 1, 0), (7, False, 1, 7), (6, True, 3, 1), (5, False, 2, None), (8, True, 1, 0)]


def model(chain, v, k, d, o):
    for f in chain:
        go, v = FORMS[f][2](v, k, d, o)
        if not go: return False, v
    return True, v


def build(chain, base, wrong):
    """The declarations and f; whether it can fail; its answers for SHOWN."""
    DECL.clear(); WRONG[0] = wrong
    # the function that form f2 makes is checked for every value its assert allows, so the chain after it counts on its own
    tails = [chain, *(chain[i + 1:] for i, f in enumerate(chain) if f == 'f2')]
    ends = lambda most: [v for c in tails for i in IN if i[0] <= most for go, v in [model(c, *i)] if go]; top = max(ends(7), default=0)
    if base == 'C': BOUND[0] = 'assert({} < usize(8));'; test = 'x < usize(8)'; c = top - (wrong == 'bound'); last = lambda v: f'u8(usize({c}) - {v})'
    else: BOUND[0] = f'let many = len(t); assert({{}} {"<=" if wrong == "bound" else "<"} many);'; test = 'x <= len(t)' if wrong == 'bound' else 'x < len(t)'; last = lambda v: f'read(element(t, {v}))'
    if wrong == 'bound' and not (top if base == 'C' else any(v >= n for n in range(9) for v in ends(n))): return None

    def go(i, v):
        if i == len(chain): return '', last(v)
        return FORMS[chain[i]][1](v, f'v{i}', i, lambda w: go(i + 1, w))
    s, e = go(0, 'x')
    text = '\n'.join(['struct P { a: usize, b: usize }', *DECL, f'fn f(x: usize, {PARAMS}) -> u8 {{ if ({test}) {{ {s} {e} }} else {{ u8(4) }} }}'])
    out = []
    for i in SHOWN:
        a, v = model(chain, *i) if i[0] < 8 else (False, 4)
        out.append(v if not a else top - v if base == 'C' else T[v])
    return text, out


def programs():
    for n in (1, 2, 3):
        for chain in itertools.product(FORMS, repeat=n):
            fs = [FORMS[c][0] for c in chain]
            if len(set(fs)) < n: continue
            for base in 'CS':
                for w in [None, 'bound'] + ['zero'] * ('d2' in chain) + ['leak', 'twice', 'after'] * ('O' in fs):
                    # a loop round an owner runs once and leaves, so the three mistakes stay mistakes there
                    b = build(chain, base, w)
                    if b: yield '-'.join(chain) + '/' + base + '/' + (w or 'right'), b


def calls(out):
    L = [f'let a = Array<u8,8>{{{",".join(f"u8({v})" for v in T)}}};']
    for n, ((x, k, d, o), v) in enumerate(zip(SHOWN, out)):
        L.append(f'let m{n} = loan_read(a) {{ |q| f(usize({x}), {str(k).lower()}, usize({d}), {"Option<usize>::None" if o is None else f"Option<usize>::Some(usize({o}))"}, array_span(q)) }}; assert(m{n} == u8({v}));')
    return 'fn main() -> unit { ' + ' '.join(L) + ' unit }\n'


def run(cmd, text=None):
    try: q = subprocess.run(cmd, input=text, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired: return -1, '', '[TIMEOUT]'
    return q.returncode, q.stdout, q.stderr


def ask(a):
    name, (text, out) = a; nl = os.path.abspath(sys.argv[1]); right = name.endswith('/right')
    row = dict(name=name, sha=__import__('hashlib').sha256(text.encode()).hexdigest()[:16])
    code = lambda r, e: 'accepted' if r == 0 else (re.search(r'\[([A-Z0-9-]+)\]', e) or ['', f'CRASH {r}'])[1]
    with tempfile.TemporaryDirectory() as d:
        p = d + '/a.nl'; open(p, 'w').write(text + '\nfn main() -> unit { unit }\n')
        r, _, e = run([nl, '--check', p]); row['check'] = code(r, e); row['at'] = (re.search(r':(\d+:\d+):', e) or ['', ''])[1]
        if r: return row
        r, c, e = run([nl, p]); row['c'] = code(r, e)
        if not right or r: return row
        open(p, 'w').write(text + '\n' + calls(out)); r, c, e = run([nl, p]); row['called'] = code(r, e)
        if r: return row
        open(d + '/a.c', 'w').write(c)
        r, _, e = run(['gcc', '-std=c17', '-O1', '-Wall', '-Wextra', '-Werror', '-fsanitize=address,undefined', '-fno-sanitize-recover=all', d + '/a.c', '-o', d + '/a'])
        if r: row['run'] = 'the C does not compile'; return row
        r, _, e = run([d + '/a']); row['run'] = 'right' if not r and not e else f'WRONG {r}'
    return row


def main():
    if len(sys.argv) > 3:
        s = importlib.util.spec_from_file_location('forms', sys.argv[3]); m = importlib.util.module_from_spec(s); sys.modules['triples'] = sys.modules['__main__']; s.loader.exec_module(m); FORMS.clear(); FORMS.update(m.FORMS)
    P = list(programs()); step = int(os.environ.get('EVERY', 1)); P = P[::step]
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(ask, P))
    json.dump(R, open(sys.argv[2], 'w'), indent=0)
    summary(R)


def summary(R):
    print('| features | right | CHECK | C | checked again with calls in main | run right | wrong | refused |\n|' + ' ---: |' * 8)
    kinds = collections.defaultdict(list)
    feat = lambda r: [FORMS[c][0] for c in r['name'].split('/')[0].split('-')]
    for r in R:
        f = feat(r); kinds[f'{len(f)}'].append(r); kinds['all'].append(r); [kinds['with ' + NAMES[x]].append(r) for x in f]
    for k in sorted(kinds):
        G = [r for r in kinds[k] if r['name'].endswith('/right')]; B = [r for r in kinds[k] if not r['name'].endswith('/right')]
        n = lambda key, v: sum(r.get(key) == v for r in G)
        print(f"| {k} | {len(G)} | {n('check', 'accepted')} | {n('c', 'accepted')} | {n('called', 'accepted')} | {n('run', 'right')} | {len(B)} | {sum(r['check'] != 'accepted' for r in B)} |")
    print('\nstops of right programs:', collections.Counter(r['check'] for r in R if r['name'].endswith('/right')).most_common())
    print('no C after CHECK:', collections.Counter(r['c'] for r in R if 'c' in r and r['c'] != 'accepted').most_common())
    print('stops with calls:', collections.Counter(r['called'] for r in R if 'called' in r and r['called'] != 'accepted').most_common())
    print('stops of wrong programs:', collections.Counter((r['name'].split('/')[2], r['check']) for r in R if not r['name'].endswith('/right')).most_common(40))
    print('runs that are not right:', [r['name'] for r in R if r.get('run', 'right') != 'right'][:20])
    ok = {r['name'].rsplit('/', 1)[0] for r in R if r['name'].endswith('/right') and r['check'] == 'accepted'}
    sharp = [r for r in R if not r['name'].endswith('/right') and r['name'].rsplit('/', 1)[0] in ok]
    print('wrong programs whose right twin is accepted (only these test a rule):', len(sharp), 'refused', sum(r['check'] != 'accepted' for r in sharp))
    print('FALSE ACCEPTANCES:', [r['name'] for r in R if not r['name'].endswith('/right') and r['check'] == 'accepted'][:40])


if __name__ == '__main__': main()
