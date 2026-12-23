import sys, pathlib, itertools
out = pathlib.Path("/tmp/w/x"); out.mkdir(exist_ok=True)
H = """struct T { a: u8, b: usize }
sum S { A, B(u8) }
fn mk(a: u8) -> T { T { a: a, b: usize(1) } }
fn ms(a: u8) -> S { if (a < u8(3)) { S::B(a) } else { S::A } }
fn once(v: u32) -> u32 { match try_allocate_one<u32>() { None => { u32(0) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); v }, } }
"""
def nd(ty, val, x, inner, own=True, d=None):
    d = d or "d" + x
    return (f"match try_allocate_one<{ty}>() {{ None => {{ unit }}, Some(g{x}) => {{ let OneBacking {{ allocation, raw }} = g{x}; let a{x} = allocation; let s{x} = into_slot<{ty}>(raw); "
      + (f"let {d} = lifetime_domain(); " if own else "") + f"let p{x} = loan_read({d}) {{ |z| initialize(s{x}, {val}, z) }}; {inner} "
      f"let e{x} = loan_exclusive_read({d}) {{ |z| destroy(p{x}, z) }}; let k{x} = erase_slot<{ty}>(e{x}); " + (f"finalize_domain({d}); " if own else "") + f"deallocate(a{x}, k{x}); unit }}, }};")
W = {  # what is alive around the loop
 "none": "LOOP",
 "dom": "let d0 = lifetime_domain(); LOOP finalize_domain(d0);",
 "dom2": "let d0 = lifetime_domain(); let d1 = lifetime_domain(); LOOP finalize_domain(d1); finalize_domain(d0);",
 "node": nd("u32", "u32(4)", "9", "LOOP"),
 "tnode": nd("T", "mk(u8(1))", "9", "LOOP"),
 "after": nd("u32", "u32(4)", "9", "") + " LOOP",
 "nodenode": nd("u32", "u32(4)", "9", nd("u32", "u32(5)", "8", "LOOP")),
 "afterinner": nd("u32", "u32(4)", "9", nd("u32", "u32(5)", "8", "") + " LOOP"),
 "destroyed": nd("u32", "u32(4)", "9", "let j = loan_read(d9) { |z| let r = ref_from_ptr(read, p9, z); read(r) }; LOOP"),
 "written": nd("u32", "u32(4)", "9", "loan_read(d9) { |z| let r = ref_from_ptr(write, p9, z); store(r, u32(3)) }; LOOP"),
 "helper_before": "let j = once(u32(4)); LOOP",
 "sumarm": "let w = ms(x); match w { A => { LOOP unit }, B(y) => { LOOP unit }, };",
 "ifarm": "if (x < u8(2)) { LOOP unit } else { unit };",
}
PAR = {"i": ("i = usize(0)", "i + usize(1)", "break unit;"),
 "u32": ("i = usize(0), t = u32(0)", "i + usize(1), t", "break unit;"),
 "bool": ("i = usize(0), t = n < usize(9)", "i + usize(1), t", "break unit;"),
 "struct": ("i = usize(0), t = mk(x)", "i + usize(1), t", "break unit;"),
 "sum": ("i = usize(0), t = ms(x)", "i + usize(1), t", "break unit;")}
B = {"raw": nd("u32", "u32(4)", "1", ""), "call": "let c = once(u32(1));", "struct": nd("T", "mk(x)", "1", ""),
 "seq": nd("u32", "u32(4)", "1", "") + " " + nd("u32", "u32(6)", "2", ""),
 "nest": nd("u32", "u32(4)", "1", nd("u32", "u32(6)", "2", "", own=False, d="d1"))}
for (w, wt), (p, (par, nxt, brk)), (b, bt) in itertools.product(W.items(), PAR.items(), B.items()):
    lp = f"loop ({par}) {{ if (i < n) {{ {bt} continue({nxt}); }} else {{ {brk} }} }};"
    (out / f"{w}-{p}-{b}.nl").write_text(H + f"fn f(n: usize, x: u8) -> unit {{ {wt.replace('LOOP', lp)} unit }}\nfn main() -> unit {{ f(usize(0), u8(1)); f(usize(1), u8(5)); f(usize(3), u8(1)); unit }}\n")
