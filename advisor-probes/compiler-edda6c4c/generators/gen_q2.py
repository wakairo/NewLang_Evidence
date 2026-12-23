import sys, pathlib
sys.argv = [sys.argv[0], "/tmp/w/k", sys.argv[1]]
src = open("/tmp/w/gen_k.py").read(); exec(src)
out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
T2 = "struct T { a: u8, b: usize }\nsum S { A, B(u8) }\n"
A = m() + ";"
raw = "match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, };"
P = {}
def one(name, params, body, nxt, cond, other, ret, sig="n: usize", pre="", call="f(usize(3))", post=""):
    for tag, b in (("a", A), ("r", raw), ("e", "")):
        lp = f"loop ({params}) {{ if ({cond}) {{ {body} {b} continue({nxt}); }} else {{ break {other}; }} }}"
        P[f"{name}_{tag}"] = T2 + f"fn f({sig}) -> {ret} {{ {pre} let out = {lp}; {post} out }}\nfn main() -> unit {{ let out = {call}; let w = out; unit }}"
one("countdown", "left = n", "", "left - usize(1)", "usize(0) < left", "usize(0)", "usize")
one("seed_formal", "i = usize(0), t = s", "", "i + usize(1), t", "i < n", "t", "u8", "n: usize, s: u8", call="f(usize(3), u8(1))")
one("struct_formal", "i = usize(0), t = s", "", "i + usize(1), t", "i < n", "t", "T", "n: usize, s: T", call="f(usize(3), T { a: u8(1), b: usize(2) })")
one("struct_local", "i = usize(0), t = s", "", "i + usize(1), t", "i < n", "t", "T", pre="let s = T { a: u8(1), b: usize(2) };")
one("sum_local", "i = usize(0), t = s", "", "i + usize(1), t", "i < n", "t", "S", pre="let s = S::B(u8(2));")
one("sum_lit", "i = usize(0), t = S::A", "", "i + usize(1), S::B(u8(1))", "i < n", "t", "S")
one("opt", "i = usize(0), t = Option<u8>::None", "", "i + usize(1), t", "i < n", "t", "Option<u8>")
one("bool", "i = usize(0), t = i0", "", "i + usize(1), t", "i < n", "t", "bool", pre="let i0 = n < usize(9);")
one("u32", "i = u32(0), t = u32(0)", "", "i + u32(1), i", "i < n", "t", "u32", sig="n: u32", call="f(u32(3))")
one("i32", "i = i32(0)", "", "i + i32(1)", "i < n", "i", "i32", sig="n: i32", call="f(i32(3))")
one("local_opt_live", "i = usize(0)", "", "i + usize(1)", "i < n", "i", "usize", pre="let w = Option<u8>::Some(u8(1));")
one("local_arr_struct", "i = usize(0)", "", "i + usize(1)", "i < n", "i", "usize", pre="let w = Array<T, 2>{T { a: u8(1), b: usize(2) }, T { a: u8(1), b: usize(2) }};")
one("arr_carry", "i = usize(0), t = w", "", "i + usize(1), t", "i < n", "usize(0)", "usize", pre="let w = Array<u8, 2>{u8(1), u8(2)};")
one("arr_in_struct", "i = usize(0)", "", "i + usize(1)", "i < n", "i", "usize", pre="let w = Option<T>::None;")
one("after_match_payload", "i = usize(0)", "", "i + usize(1)", "i < n", "i", "usize", pre="let w = S::B(u8(3)); match w { A => { unit }, B(x) => { unit }, };")
one("after_borrow_match", "i = usize(0)", "", "i + usize(1)", "i < n", "i", "usize", pre="let w = S::B(u8(3)); loan_read(w) { |r| match r { A => { unit }, B(x) => { let y = read(x); unit }, } };")
one("after_loan", "i = usize(0)", "", "i + usize(1)", "i < n", "i", "usize", pre="let w = u8(3); loan_write(w) { |r| store(r, u8(4)) };")
one("two_params_dep", "i = usize(0), j = n", "", "i + usize(1), i", "i < n", "j", "usize")
one("prior_loop_val", "i = usize(0), t = z", "", "i + usize(1), t", "i < n", "t", "u8", pre="let z = loop (i = usize(0)) { if (i < n) { continue(i + usize(1)); } else { break u8(3); } };")
one("prior_alloc_val", "i = usize(0), t = z", "", "i + usize(1), t", "i < n", "t", "u8", pre="let z = " + m("u8(0)", "", "v") + ";")
one("node_struct_val", "i = usize(0), t = z", "", "i + usize(1), t", "i < n", "t", "u8", pre="let z = match try_allocate_one<T>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); u8(1) }, };")
one("unit_param", "i = usize(0), t = unit", "", "i + usize(1), unit", "i < n", "i", "usize")
one("addr", "i = usize(0)", "let k = i;", "k + usize(1)", "i < n", "i", "usize")
for name, text in P.items():
    (out / (name + ".nl")).write_text(text + "\n")
