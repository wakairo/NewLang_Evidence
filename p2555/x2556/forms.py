"""One search that writes and then returns, in every way of writing it."""
import itertools
H = "HeapArray<u8>"
DECL = f"""struct P {{ a: usize, b: usize }}
struct Ring {{ data: {H}, head: usize }}
sum Flag {{ Yes, No, }}
sum Num {{ At(usize), Missing, }}
sum Ans {{ Bare, With({H}), }}
fn put(s: span<write,u8>, i: usize, v: u8) -> unit {{ if (i < len(s)) {{ store(element(s, i), v) }} else {{ unit }} }}
fn get(s: span<read,u8>, i: usize) -> u8 {{ if (i < len(s)) {{ read(element(s, i)) }} else {{ u8(0) }} }}
fn set(r: ref<write,usize>, v: usize) -> unit {{ store(r, v) }}
fn end(h: {H}) -> unit {{ release_heap(h) }}
fn pick(n: usize) -> Option<usize> {{ if (n > usize(1)) {{ Option<usize>::Some(n) }} else {{ Option<usize>::None }} }}
"""
# type, found, missed, statement that ends r and asserts what it was (HIT is a bool)
RES = {
 "unit": ("unit", "unit", "unit", ""),
 "int": ("usize", "usize(1)", "usize(2)", "let e = if (hit) { usize(1) } else { usize(2) }; let q = r; assert(q == e);"),
 "prod": ("P", "P { a: usize(1), b: usize(3) }", "P { a: usize(2), b: usize(3) }", "let e = if (hit) { usize(1) } else { usize(2) }; let q = r@a; assert(q == e);"),
 "flag": ("Flag", "Flag::Yes", "Flag::No", "let f = match r { Yes => { usize(1) }, No => { usize(0) }, }; let e = if (hit) { usize(1) } else { usize(0) }; let q = f; assert(q == e);"),
 "num": ("Num", "Num::At(n)", "Num::Missing", "let f = match r { At(k) => { k }, Missing => { usize(0) }, }; let e = if (hit) { n } else { usize(0) }; let q = f; assert(q == e);"),
 "opt": ("Option<usize>", "Option<usize>::Some(n)", "Option<usize>::None", "let f = match r { Some(k) => { k }, None => { usize(0) }, }; let e = if (hit) { n } else { usize(0) }; let q = f; assert(q == e);"),
 "heap": (H, "h", "h", "let g = loan_read(r) { |x| get(array_span(x), usize(0)) }; release_heap(r); assert(g == u8(HV));"),
 "ans": ("Ans", "Ans::With(h)", "Ans::Bare", "let f = match r { With(k) => { release_heap(k); usize(1) }, Bare => { usize(0) }, }; let e = if (hit) { usize(1) } else { usize(0) }; let q = f; assert(q == e);"),
 "opth": (f"Option<{H}>", f"Option<{H}>::Some(h)", f"Option<{H}>::None", "let f = match r { Some(k) => { release_heap(k); usize(1) }, None => { usize(0) }, }; let e = if (hit) { usize(1) } else { usize(0) }; let q = f; assert(q == e);"),
}
OWN = ("heap", "ans", "opth")
# formal, write of v, place in the caller, how it is lent, how the caller reads it
TARGET = {'none': ('', 'unit;', '', '', ''), 'elem': ('w: span<write,P>, j: usize, ', 'if (j < len(w)) { let e = element(w, j); store(e@a, usize(%d)) } else { unit };', 'let c = Array<P,3>{P { a: usize(9), b: usize(8) }, P { a: usize(9), b: usize(8) }, P { a: usize(9), b: usize(8) }};', 'array_span(w), usize(1), ', 'loan_read(c) { |x| let s = array_span(x); if (usize(1) < len(s)) { let e = element(s, usize(1)); read(e@a) } else { usize(0) } }'), 'elemref': ('w: span<write,P>, j: usize, ', 'if (j < len(w)) { let e = element(w, j); set(e@a, usize(%d)) } else { unit };', 'let c = Array<P,3>{P { a: usize(9), b: usize(8) }, P { a: usize(9), b: usize(8) }, P { a: usize(9), b: usize(8) }};', 'array_span(w), usize(1), ', 'loan_read(c) { |x| let s = array_span(x); if (usize(1) < len(s)) { let e = element(s, usize(1)); read(e@a) } else { usize(0) } }'), 'elemsum': ('w: span<write,Option<usize>>, j: usize, ', 'if (j < len(w)) { let e = element(w, j); store(e, Option<usize>::Some(usize(%d))) } else { unit };', 'let c = Array<Option<usize>,3>{Option<usize>::Some(usize(9)), Option<usize>::Some(usize(9)), Option<usize>::None};', 'array_span(w), usize(1), ', 'loan_read(c) { |x| let s = array_span(x); if (usize(1) < len(s)) { let e = element(s, usize(1)); let o = read(e); match o { Some(k) => { k }, None => { usize(0) }, } } else { usize(0) } }')}
SHAPES = ("all-return", "end-break", "break", "flag", "extracted", "if-return", "if", "match-return", "match")
LOOPS = SHAPES[:5]
def cells():
    for res, target, shape in itertools.product(RES, TARGET, SHAPES):
        if target == "none": writes = [(0, 0, 0)]
        else: writes = [x for x in itertools.product((0, 1), repeat=3) if any(x) and (shape in LOOPS or not x[2])]
        for w in writes: yield res, target, shape, w
def body(res, target, shape, w, name="find"):
    ty, found, missed, _ = RES[res]; formal, wr, *_ = TARGET[target]
    hit, end, step = [(wr % v if x and "%" in wr else "") for x, v in zip(w, (1, 2, 5))]
    own = res in OWN or target == "own"
    fin = "release_heap(h); " if own and res not in OWN else ""
    miss = "release_heap(h); " if own and res != "heap" else ""
    h = f"h: {H}, " if own else ""
    F, M = f"{hit} {fin}", f"{end} {miss}"
    head = f"fn {name}({formal}{h}n: usize) -> {ty} {{ "
    def loop(stop, last, pre=""): return f"{pre}loop (i = usize(0)) {{ if (i < n) {{ if (i == usize(1)) {{ {stop} }} else {{ {step} continue(i + usize(1)); }} }} else {{ {last} }} }}"
    if shape in ("all-return", "extracted"): b = loop(f"{F}return {found};", f"{M}return {missed};")
    elif shape == "end-break": b = loop(f"{F}return {found};", "break unit;") + f"; {M}{missed}"
    elif shape == "break": b = loop(f"{F}break {found};", f"{M}break {missed};")
    elif shape == "flag": b = loop("break true;", "break false;", "let hit = ") + f"; if (hit) {{ {F}{found} }} else {{ {M}{missed} }}"
    elif shape == "if-return": b = f"if (n > usize(1)) {{ {F}return {found}; }} else {{ {M}return {missed}; }}"
    elif shape == "if": b = f"if (n > usize(1)) {{ {F}{found} }} else {{ {M}{missed} }}"
    elif shape == "match-return": b = f"match pick(n) {{ Some(k) => {{ {F}return {found}; }}, None => {{ {M}return {missed}; }}, }}"
    else: b = f"match pick(n) {{ Some(k) => {{ {F}{found} }}, None => {{ {M}{missed} }}, }}"
    s = head + b + " }\n"
    if shape == "extracted" and name == "find":
        a = ("w, j, " if formal else "") + ("h, " if own else "")
        s = body(res, target, "all-return", w, "inner") + f"fn find({formal}{h}n: usize) -> {ty} {{ let r = inner({a}n); r }}\n"
    return s
def new(x, undo): return f"let {x} = match try_heap_array<u8>(usize(2)) {{ None => {{ {undo}return unit; }}, Some(z) => {{ z }}, }}; loan_write({x}) {{ |x| put(array_span(x), usize(0), u8(9)) }};"
def program(res, target, shape, w):
    own = res in OWN or target == "own"; _, _, place, lend, see = TARGET[target]
    pre = undo = ""
    if see in ("heap", "ring"): pre = new("d", ""); undo = "release_heap(d); "
    if see == "ring": place = "let c = Ring { data: d, head: usize(9) };"; undo = "let Ring { data, head } = c; release_heap(data); "
    if own: place += new("h", undo)
    who = "d" if see == "heap" else "c"
    call = f"find({'h, ' if own else ''}n)" if not lend else f"loan_write({who}) {{ |w| find({lend}{'h, ' if own else ''}n) }}"
    use = RES[res][3].replace("u8(HV)", "want8" if target == "own" else "u8(9)")
    if see == "heap": see_ = "let g8 = loan_read(d) { |x| get(array_span(x), usize(0)) }; release_heap(d); assert(g8 == want8);"
    elif see == "ring": see_ = "let Ring { data, head } = c; release_heap(data); assert(head == want);"
    elif see: see_ = f"let y = {see}; assert(y == want);"
    else: see_ = ""
    vals = []
    for n in (0, 1, 2, 5):
        v = 9
        if shape in LOOPS and w[2] and n > 0: v = 5
        if n > 1: v = 1 if w[0] else v
        else: v = 2 if w[1] else v
        vals.append(f"run(usize({n}), {'true' if n > 1 else 'false'}, usize({v}), u8({v}));")
    return DECL + body(res, target, shape, w) + f"fn run(n: usize, hit: bool, want: usize, want8: u8) -> unit {{ {pre} {place} let r = {call}; {use} {see_} unit }}\nfn main() -> unit {{ {' '.join(vals)} unit }}\n"
