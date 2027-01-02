"""learn.py NEWLANGC... -- a function that learns a fact on only one of its ways out (#2703).
What it learned holds on that way, and its caller must not use it. Every program but those of `each way` is wrong."""
import collections, itertools, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
S = 'struct N { a: usize, b: usize }\n'
H = 'HeapArray<u8>'
# kind: parameters, how the callee reads, the fact F over what it reads, arguments, and what the caller does that needs F (or its opposite)
T4 = 'let ta = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; '
ix = lambda e: f'loan_read(ta) {{ |j| read(element(array_span(j), {e})) }}'
K = {
 'a number': ('n: usize', '', 'n < usize(4)', 'x', T4, ix('x'), 'x - usize(4)'),
 'a number behind a ref': ('r: ref<read,usize>', 'let n = read(r); ', 'n < usize(4)', None, T4 + 'let v = x; ', ix('v'), 'v - usize(4)'),
 'a number behind a ref to write': ('r: ref<write,usize>', 'let n = read(r); ', 'n < usize(4)', None, T4 + 'let v = x; ', ix('v'), 'v - usize(4)'),
 'a field behind a ref': ('r: ref<read,N>', 'let n = read(r@b); ', 'n < usize(4)', None, T4 + 'let v = N { a: x, b: x }; ', ix('v@b'), 'v@b - usize(4)'),
 'two numbers': ('m: usize, n: usize', '', 'n <= m', 'y, x', '', 'u8(y - x)', 'u8(x - y)'),
 'two fields behind a ref': ('r: ref<read,N>', 'let m = read(r@a); let n = read(r@b); ', 'n <= m', None, 'let v = N { a: y, b: x }; ', 'u8(v@a - v@b)', 'u8(v@b - v@a)'),
 'a number and a length': ('s: span<read,u8>, n: usize', '', 'n < len(s)', 's', T4, None, None),
 'a tag': ('o: Option<u8>', '', None, 'o', '', None, None),
}
def learn(kind, how):
    par, rd, F, *_ = K[kind]
    if F is None: # the variant
        yes = {'if': 'match o { None => { return unit; }, Some(k) => { unit }, }; '}[how]
        return yes
    return rd + (f'if ({F}) {{ unit }} else {{ return unit; }}; ' if how == 'if' else f'assert({F}); ')
WAY = {
 'if, the rest leaves': lambda a, i: i,
 'leaves, then asserts': lambda a, i: f'if (c) {{ return unit; }} else {{ unit }}; {a}',
 'leaves in the other arm, then asserts': lambda a, i: f'if (c) {{ unit }} else {{ return unit; }}; {a}',
 'asserts and leaves': lambda a, i: f'if (c) {{ {a}return unit; }} else {{ unit }}; ',
 'asserts in an arm': lambda a, i: f'if (c) {{ {a}unit }} else {{ unit }}; ',
 'leaves in a match, then asserts': lambda a, i: f'match z {{ None => {{ return unit; }}, Some(k1) => {{ unit }}, }}; {a}',
 'leaves a loop, then asserts': lambda a, i: f'loop (i = u8(0)) {{ if (c) {{ return unit; }} else {{ unit }}; if (i < u8(2)) {{ continue(i + u8(1)); }} else {{ break unit; }} }}; {a}',
 'asserts in a round': lambda a, i: f'loop (i = u8(0)) {{ if (i < k) {{ {a}continue(i + u8(1)); }} else {{ break unit; }} }}; ',
 'asserts after a break': lambda a, i: f'loop (i = u8(0)) {{ if (c) {{ break unit; }} else {{ unit }}; {a}break unit; }}; ',
 'two ways leave': lambda a, i: f'if (c) {{ return unit; }} else {{ unit }}; if (e) {{ {a}return unit; }} else {{ unit }}; ',
 'each way': lambda a, i: a,
 'each way, and leaves': lambda a, i: f'if (c) {{ {a}return unit; }} else {{ unit }}; {a}',
}
X = 'c: bool, e: bool, k: u8, z: Option<u8>'
def programs():
    for kind, way, by, use in itertools.product(K, WAY, ('call', 'two calls', 'in an arm', 'in a round', 'in place', 'twice'), ('yes', 'no')):
        par, rd, F, args, pre, yes, no = K[kind]
        a = rd + f'assert({F}); ' if F else 'let q0 = match o { None => { assert(false); u8(0) }, Some(k2) => { k2 }, }; '
        i = rd + f'if ({F}) {{ unit }} else {{ return unit; }}; ' if F else 'match o { None => { return unit; }, Some(k2) => { unit }, }; '
        body = WAY[way](a, i) + 'unit'
        name = f'{kind} / {way} / {by} / {use}'
        h = S + f'fn h({par}, {X}) -> unit {{ {body} }}\n'
        if by == 'in place':
            continue
        arg = args or 'r0'
        if kind == 'a number and a length':
            arg = 's0, x'
        call = f'h({arg}, c, e, k, z); '
        if by == 'two calls':
            names = ', '.join(p.split(':')[0].strip() for p in re.sub(r'<[^>]*>', '', par).split(','))
            h += f'fn h2({par}, {X}) -> unit {{ h({names}, c, e, k, z) }}\n'; call = call.replace('h(', 'h2(', 1)
        if by == 'in an arm': call = f'if (e) {{ {call}unit }} else {{ unit }}; '
        if by == 'in a round': call = f'loop (i9 = u8(0)) {{ if (i9 < k) {{ {call}continue(i9 + u8(1)); }} else {{ break unit; }} }}; '
        if by == 'twice': call += call
        if 'behind' in kind:
            call = f'loan_{"write" if "write" in kind else "read"}(v) {{ |r0| {call}unit }}; '
        if kind == 'a number and a length':
            f = T4 + f'loan_read(ta) {{ |j| let s0 = array_span(j); {call}' + ('read(element(s0, x))' if use == 'yes' else 'u8(x - usize(4))') + ' }'
        elif kind == 'a tag':
            f = f'let o = if (x < usize(3)) {{ Option<u8>::None }} else {{ Option<u8>::Some(k) }}; {call}' + ('let w = match o { None => { usize(9) }, Some(k3) => { usize(0) }, }; ' if use == 'yes' else 'let w = match o { None => { usize(0) }, Some(k3) => { usize(9) }, }; ') + T4 + ix('w')
        else: f = pre + call + (yes if use == 'yes' else no if no.startswith('u8') else f'u8({no})')
        yield name, h + f'export(c) fn go(x: usize, y: usize, c: bool, e: bool, k: u8) -> u8 {{ let z = if (e) {{ Option<u8>::None }} else {{ Option<u8>::Some(k) }}; {f} }}\nfn main() -> unit {{ unit }}\n'
if __name__ == '__main__':
    P = list(programs()); right = lambda n: 'each way' in n and '/ yes' in n and 'in an arm' not in n and 'in a round' not in n
    for b in sys.argv[1:]:
        one = lambda x: (x[0], subprocess.run([b, '--check', '/dev/stdin'], input=x[1], capture_output=True, text=True))
        R = list(ThreadPoolExecutor(4).map(one, P)); code = lambda q: 'accepted' if q.returncode == 0 else (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or ['', '?'])[1]
        for lab, w in (('right', True), ('wrong', False)):
            print(b, lab, dict(collections.Counter(code(q) for n, q in R if right(n) == w)))
        A = [n for n, q in R if not right(n) and q.returncode == 0]; print('  WRONG ACCEPTED', len(A), A[:10])
        ex = {}; [ex.setdefault((n.split(' / ')[0], code(q)), q.stderr[:230]) for n, q in R]
        if '-v' in sys.argv or b == sys.argv[1]: [print('  ', k, v.replace('\n', ' ')) for k, v in ex.items() if k[1] not in ('accepted',)]
