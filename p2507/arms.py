"""Every pair of arms that keep, end, wrap or lose one owner, joined in six ways, with an early return after the join.

python3 arms.py newlangc...   A leaking arm must be refused, any other pair accepted.
"""
import itertools, subprocess, sys, tempfile, os
H = 'HeapArray<u8>'; O = f'Option<{H}>'
PRE = (f"struct Text {{ data: {H}, used: usize }}\n"
       f"fn end(o: {O}) -> unit {{ match o {{ None => {{ unit }}, Some(a) => {{ release_heap(a) }}, }} }}\n")
MK = "match try_heap_array<u8>(n) { None => { LEAVE }, Some(k) => { k }, }"
MB = MK.replace("LEAVE", "release_heap(a); LEAVE")
OPT = f"let o = {O}::Some(a);"
OPEN = "let Text { data, used } = t;"
ARMS = {  # name: (statements, value)
    'keep': ("", "a"), 'new': ("release_heap(a);", MK),
    'wrap': (f"let t = Text {{ data: a, used: n }}; {OPEN}", "data"),
    'both': (f"let b = {MB}; release_heap(b);", "a"),
    'opt': (OPT, "match o { None => { LEAVE }, Some(k) => { k }, }"),
    'swap': (f"let b = {MB}; release_heap(a);", "b"),
    'field': (f"let b = {MB}; let t = Text {{ data: b, used: n }}; release_heap(a); {OPEN}", "data"),
    'end': ("let o = try_heap_array<u8>(n); end(o);", "a"),
    'lose': ("", MK), 'wraplose': ("let t = Text { data: a, used: n };", MK),
    'bothlose': (f"let b = {MB};", "a"), 'optlose': (OPT, MK),
    'fieldlose': (f"let b = {MB}; let t = Text {{ data: b, used: n }};", "a"),
    'left': ("let o = try_heap_array<u8>(n);", "a"),
    'twice': ("release_heap(a);", "a"), 'wraptwice': ("let t = Text { data: a, used: n };", "a"),
}
BAD = {n for n in ARMS if 'lose' in n or 'twice' in n} | {'left'}
SPIN = "loop () { continue(); }"
FORMS = {  # name: (result type, how an arm leaves early, the value it gives)
    'if': ('unit', 'return unit;', None), 'match': ('unit', 'return unit;', None),
    'return': (H, SPIN, "{}"), 'some': (O, f"return {O}::None;", O + "::Some({})"),
    'loop': ('unit', 'return unit;', None),
    'struct': ('Text', SPIN, "Text {{ data: {}, used: n }}")}


def source(form, x, y):
    result, leave, give = FORMS[form]
    def arm(n):
        head, value = (t.replace("LEAVE", leave) for t in ARMS[n])
        if form == 'loop': return f"{head} let last = {value}; break last;"
        return f"{head} {value}" if give is None else f"{head} let last = {value}; return {give.format('last')};"
    after = "if (c) { release_heap(r); return unit; } else { unit };\n    release_heap(r)"
    if form == 'loop':
        body = f"let r = loop () {{ if (c) {{ {arm(x)} }} else {{ {arm(y)} }} }};\n    {after}"
    elif form == 'match':
        body = f"let r = match q {{ None => {{ {arm(x)} }}, Some(z) => {{ {arm(y)} }}, }};\n    {after}"
    else:
        body = f"if (c) {{ {arm(x)} }} else {{ {arm(y)} }}"
        if give is None:
            body = f"let r = {body};\n    {after}"
    caller = {
        'return': "let r = f(c, q, n, a);",
        'some': "let r = match f(c, q, n, a) { None => { return unit; }, Some(k) => { k }, };",
        'struct': "let Text { data: r, used } = f(c, q, n, a);",
    }.get(form)
    if caller:
        caller = f"fn g(c: bool, q: Option<u8>, n: usize, a: {H}) -> unit {{\n    {caller}\n    {after}\n}}\n"
    return PRE + f"fn f(c: bool, q: Option<u8>, n: usize, a: {H}) -> {result} {{\n    {body}\n}}\n{caller or ''}fn main() -> unit {{ unit }}\n"


for compiler in sys.argv[1:]:
    leaked, refused, count = [], {}, 0
    with tempfile.TemporaryDirectory() as work:
        file = os.path.join(work, 'x.nl')
        for form, x, y in itertools.product(FORMS, ARMS, ARMS):
            with open(file, 'w') as out: out.write(source(form, x, y))
            q = subprocess.run([compiler, '--check', file], capture_output=True, text=True); count += 1
            if x in BAD or y in BAD:
                if q.returncode == 0: leaked.append((form, x, y))
            elif q.returncode:
                refused.setdefault((form, q.stderr.split('[')[-1].split(']')[0]), []).append((x, y))
    print(compiler, count, 'false accept', leaked, 'refused good', {k: (len(v), v[:4]) for k, v in refused.items()})
