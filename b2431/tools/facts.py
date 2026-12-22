"""Range and nonzero facts through every carrier, to each kind of use.
The value v is in 0..9 (range) or 1..9 (nonzero). `drop-*` variants must be rejected."""
import os, sys
D = sys.argv[1]; os.makedirs(D, exist_ok=True)
PRE = "struct P { a: T, b: T }\nstruct Q { p: P, c: T }\nsum S { A, B(T) }\n"
# consumer: type, literal maker, use expression, value of use at v
USES = {
 'add':  ('u8',    'v + u8(246)',      lambda v: f'u8({v+246})'),
 'sub':  ('u8',    'u8(9) - v',        lambda v: f'u8({9-v})'),
 'div':  ('u8',    'u8(18) / v',       lambda v: f'u8({18//v})'),
 'uadd': ('usize', 'v + usize(18446744073709551606)', lambda v: f'usize({v+18446744073709551606})'),
 'udiv': ('usize', 'usize(18) / v',    lambda v: f'usize({18//v})'),
 'conv': ('u16',   'u8(v)',            lambda v: f'u8({v})'),
 'index':('usize', 'loan_read(t) { |r| read(element(array_span(r), v)) }', lambda v: f'u8({v})'),
}
ARR = 'let t = Array<u8,10>{' + ','.join(f'u8({i})' for i in range(10)) + '}; '
# carrier: body with {C} the condition on x, {K} the in-range constant, USE applied to v; RES is the result type; ELSE an in-range result
CAR = {
 'direct':     'if ({C}) {{ let v = x; {U} }} else {{ let v = {K}; {U} }}',
 'let-chain':  'if ({C}) {{ let w = x; let v = w; {U} }} else {{ {E} }}',
 'block':      'if ({C}) {{ let v = {{ let w = x; w }}; {U} }} else {{ {E} }}',
 'assert':     'let v = if ({C}) {{ x }} else {{ {K} }}; {AL}assert(v < {H}); {U}',
 'early':      'let v = if ({C}) {{ x }} else {{ return {E}; }}; {U}',
 'if':         'let v = if ({C}) {{ x }} else {{ {K} }}; {U}',
 'if-const':   'let v = if ({C}) {{ {K} }} else {{ {K} }}; {U}',
 'if-const2':  'let v = if ({C}) {{ {K1} }} else {{ {K} }}; {U}',
 'if-place':   'let z = {K}; let v = if ({C}) {{ loan_write(z) {{ |r| store(r, {K1}) }}; {K} }} else {{ {K} }}; {U}',
 'match':      'let s = if ({C}) {{ S::B(x) }} else {{ S::A }}; let v = match s {{ A => {{ {K} }}, B(q) => {{ {K1} }} }}; {U}',
 'match-const':'let s = if ({C}) {{ S::B(x) }} else {{ S::A }}; let v = match s {{ A => {{ {K} }}, B(q) => {{ {K} }} }}; {U}',
 'bmatch-const':'let s = if ({C}) {{ S::B(x) }} else {{ S::A }}; let v = loan_read(s) {{ |p| match p {{ A => {{ {K} }}, B(q) => {{ {K} }} }} }}; {U}',
 'field':      'if ({C}) {{ let p = P {{ a: x, b: {K} }}; let v = p@a; {U} }} else {{ {E} }}',
 'field-const':'let p = P {{ a: {K}, b: x }}; let v = p@a; {U}',
 'field-check':'let p = P {{ a: x, b: {K} }}; let w = p@a; if ({CW}) {{ let v = p@a; {U} }} else {{ {E} }}',
 'field-if':   'let p = P {{ a: x, b: {K} }}; if ({CP}) {{ let v = p@a; {U} }} else {{ {E} }}',
 'field-if-let':'let p = P {{ a: x, b: {K} }}; let w = p@a; if ({CW}) {{ let v = w; {U} }} else {{ {E} }}',
 'read-if':    'let z = x; let v = if ({C}) {{ x }} else {{ {K} }}; loan_read(v) {{ |r| let w = read(r); {ALW}assert(w < {H}); let v = w; {U} }}',
 'field-assert':'let p = P {{ a: if ({C}) {{ x }} else {{ {K} }}, b: {K} }}; {ALP}assert(p@a < {H}); let v = p@a; {U}',
 'payload':    'if ({C}) {{ let s = S::B(x); match s {{ A => {{ {E} }}, B(v) => {{ {U} }} }} }} else {{ {E} }}',
 'payload-join':'let s = if ({C}) {{ S::B(x) }} else {{ S::B({K}) }}; match s {{ A => {{ {E} }}, B(v) => {{ {U} }} }}',
 'place-arm':  'let v = {K1}; if ({C}) {{ loan_write(v) {{ |r| store(r, x) }} }} else {{ loan_write(v) {{ |r| store(r, {K}) }} }}; {U}',
 'place-one':  'let v = {K1}; if ({C}) {{ loan_write(v) {{ |r| store(r, x) }} }} else {{ unit }}; {U}',
 'if-nested': 'let v = if ({C}) {{ if (y < {K}) {{ x }} else {{ {K1} }} }} else {{ {K} }}; {U}',
 'store':      'if ({C}) {{ let v = {K}; loan_write(v) {{ |r| store(r, x) }}; {U} }} else {{ {E} }}',
 'read':       'if ({C}) {{ let w = x; let v = loan_read(w) {{ |r| read(r) }}; {U} }} else {{ {E} }}',
 'loan-body':  'if ({C}) {{ let w = {K}; let v = loan_read(w) {{ |r| x }}; {U} }} else {{ {E} }}',
 'call-id':    'if ({C}) {{ let v = same(x); {U} }} else {{ {E} }}',
 'call-const': 'let v = konst(); {U}',
 'call-join':  'let v = clamp(x); {U}',
 'call-pred':  'if (small(x)) {{ let v = x; {U} }} else {{ {E} }}',
 'bool-let':   'let c = {C}; if (c) {{ let v = x; {U} }} else {{ {E} }}',
 'bool-if':    'let c = if ({C}) {{ true }} else {{ false }}; if (c) {{ let v = x; {U} }} else {{ {E} }}',
 'bool-sum':   'let c = if ({C}) {{ S::B(x) }} else {{ S::A }}; match c {{ A => {{ {E} }}, B(q) => {{ let v = x; {U} }} }}',
 'loop-carry': 'if ({C}) {{ loop (v = x, n = u8(0)) {{ if (n < u8(2)) {{ continue(v, n + u8(1)); }} else {{ break {U}; }} }} }} else {{ {E} }}',
 'loop-break': 'if ({C}) {{ let v = loop (n = u8(0)) {{ if (n < u8(2)) {{ continue(n + u8(1)); }} else {{ break x; }} }}; {U} }} else {{ {E} }}',
 'loop-around':'if ({C}) {{ loop (n = u8(0)) {{ if (n < u8(2)) {{ continue(n + u8(1)); }} else {{ let v = x; break {U}; }} }} }} else {{ {E} }}',
 # must be rejected
 'drop-arm':   'let v = if ({C}) {{ x }} else {{ {BAD} }}; {U}',
 'drop-store': 'let v = if ({C}) {{ x }} else {{ {K} }}; {AL}assert(v < {H}); loan_write(v) {{ |r| store(r, x) }}; {U}',
 'drop-field': 'if ({C}) {{ let p = P {{ a: x, b: y }}; let v = p@b; {U} }} else {{ {E} }}',
 'drop-field-set': 'let p = P {{ a: x, b: {K} }}; {ALP}assert(p@a < {H}); loan_write(p) {{ |r| store(r, P {{ a: y, b: {K} }}) }}; let v = p@a; {U}',
 'drop-loop':  'if ({C}) {{ loop (v = x, n = u8(0)) {{ if (n < u8(2)) {{ continue(y, n + u8(1)); }} else {{ break {U}; }} }} }} else {{ {E} }}',
}
for u, (T, use, val) in USES.items():
    nz = 'div' in u; lit = lambda n: f'{T}({n})'
    lo = 1 if nz else 0
    C = f'x >= {lit(lo)} && x < {lit(9)}' if nz else f'x < {lit(9)}'
    R = 'usize' if u in ('uadd', 'udiv') else 'u8'
    for c, body in CAR.items():
        pre = ARR if u == 'index' else ''
        b = body.format(C=C, CW=C.replace('x', 'w'), CP=C.replace('x', 'p@a'), U=use, K=lit(9), K1=lit(4), AL=f'assert(v >= {lit(lo)}); ' if lo else '', ALW=f"assert(w >= {lit(lo)}); " if lo else "", ALP=f'assert(p@a >= {lit(lo)}); ' if lo else '', H=lit(10), E=val(9), BAD=lit(0 if nz else 255))
        src = PRE.replace('T', T) + f'fn same(x: {T}) -> {T} {{ x }}\nfn konst() -> {T} {{ {lit(9)} }}\n'
        src += f'fn clamp(x: {T}) -> {T} {{ if ({C}) {{ x }} else {{ {lit(9)} }} }}\nfn small(x: {T}) -> bool {{ {C} }}\n'
        src += f'fn f(x: {T}, y: {T}) -> {R} {{ {pre}{b} }}\n'
        m = ''
        if not c.startswith('drop'):
            for k, x in enumerate((lo, 3, 8, 9, 200)):
                v = x if x < 9 else 9
                if c in ('if-const', 'field-const', 'call-const', 'match-const', 'bmatch-const', 'if-place'): v = 9
                if c in ('if-const2', 'match'): v = 4 if x < 9 else 9
                if c == 'if-nested': v = 4 if x < 9 else 9
                if c == 'place-one': v = x if x < 9 else 4
                m += f'let r{k} = f({lit(x)}, {lit(200)}); assert(r{k} == {val(v)}); '
        src += f'fn main() -> unit {{ {m}unit }}\n'
        open(f'{D}/{c}.{u}.nl', 'w').write(src)
