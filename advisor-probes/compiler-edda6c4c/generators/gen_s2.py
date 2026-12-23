import sys, pathlib
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
sys.argv = [sys.argv[0], "/tmp/w/k"]
exec(open("/tmp/w/gen_k.py").read().split("P = {")[0])
out = pathlib.Path("/tmp/w/s2"); out.mkdir(exist_ok=True)
H = """struct T { a: u8, b: usize }
struct N { t: T, c: u8 }
sum S { A, B(u8) }
sum R { Ok(T), No }
fn mk(a: u8) -> T { T { a: a, b: usize(1) } }
fn mr(a: u8) -> R { if (a < u8(3)) { R::Ok(T { a: a, b: usize(1) }) } else { R::No } }
fn ms(a: u8) -> S { if (a < u8(3)) { S::B(a) } else { S::A } }
"""
raw = "match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, };"
P = {}
def t(name, pre, init, sig="n: usize, x: u8", call="f(usize(3), u8(1))"):
    for tag, b in (("a", raw), ("e", "")):
        P[f"{name}_{tag}"] = H + f"fn f({sig}) -> unit {{ {pre} let out = loop (i = usize(0), t = {init}) {{ if (i < n) {{ {b} continue(i + usize(1), t); }} else {{ break t; }} }}; unit }}\nfn main() -> unit {{ {call}; unit }}"
def u(name, body, sig="n: usize, x: u8", call="f(usize(3), u8(1))"):
    for tag, b in (("a", raw), ("e", "")):
        lp = f"loop (i = usize(0)) {{ if (i < n) {{ {b} continue(i + usize(1)); }} else {{ break unit; }} }};"
        P[f"{name}_{tag}"] = H + f"fn f({sig}) -> unit {{ {body.replace('LOOP', lp)} unit }}\nfn main() -> unit {{ {call}; unit }}"
t("lit_nested", "", "N { t: T { a: x, b: n }, c: x }")
t("call_struct", "", "mk(x)")
t("call_sum", "", "ms(x)")
t("call_sum_struct", "", "mr(x)")
t("let_call_sum", "let s = mr(x);", "s")
t("joined_struct", "let s = if (x < u8(2)) { T { a: x, b: n } } else { T { a: u8(1), b: n } };", "s")
t("joined_sum", "let s = if (x < u8(2)) { R::No } else { R::Ok(mk(x)) };", "s")
t("field", "let s = N { t: T { a: x, b: n }, c: x };", "s@t")
t("scalar_field", "let s = N { t: T { a: x, b: n }, c: x };", "s@c")
t("elem", "let s = Array<T, 2>{mk(x), mk(x)};", "loan_read(s) { |r| read(element(array_span(r), usize(1))) }")
t("read_ref", "", "read(o)", "n: usize, o: ref<read, T>", "let q = mk(u8(1)); loan_read(q) { |r| f(usize(3), r) }")
t("read_ref_sum", "", "read(o)", "n: usize, o: ref<read, S>", "let q = ms(u8(1)); loan_read(q) { |r| f(usize(3), r) }")
t("bool_eq", "", "x == u8(0)")
t("match_val", "let s = ms(x);", "match s { A => { u8(0) }, B(v) => { v }, }")
u("ref_sum_unused", "LOOP", "n: usize, o: ref<read, S>", "let q = ms(u8(1)); loan_read(q) { |r| f(usize(3), r) }")
u("ref_sum_arm", "match o { A => { LOOP unit }, B(v) => { LOOP unit }, };", "n: usize, o: ref<read, S>", "let q = ms(u8(1)); loan_read(q) { |r| f(usize(3), r) }")
u("ref_sumw_arm", "match o { A => { LOOP unit }, B(v) => { LOOP store(v, u8(2)); unit }, };", "n: usize, o: ref<write, S>", "let q = ms(u8(1)); loan_write(q) { |r| f(usize(3), r) }")
u("ref_opt_arm", "match o { None => { LOOP unit }, Some(v) => { LOOP unit }, };", "n: usize, o: ref<read, Option<u8>>", "let q = Option<u8>::Some(u8(1)); loan_read(q) { |r| f(usize(3), r) }")
u("elem_ref_live", "let a = Array<u8, 3>{x, x, x}; loan_write(a) { |r| let e = element(array_span(r), usize(1)); LOOP store(e, x) };")
u("field_ref_live", "let a = mk(x); loan_write(a) { |r| let e = r@a; LOOP unit };")
u("two_refs", "LOOP", "n: usize, o: ref<read, u8>, w: ref<write, u8>", "let q = u8(1); let z = u8(2); loan_read(q) { |r| loan_write(z) { |s| f(usize(3), r, s) } }")
u("none_arm", "match try_allocate_one<u8>() { None => { LOOP unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, };")
u("ptr_param", "LOOP", "n: usize, p: ptr<u8>", "match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let s = into_slot<u8>(raw); let d = lifetime_domain(); let p = loan_read(d) { |z| initialize(s, u8(4), z) }; f(usize(3), p); let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<u8>(e); finalize_domain(d); deallocate(allocation, k); unit }, }")
u("dom_param", "LOOP", "n: usize, d: ref<read, LifetimeDomain>", "let d = lifetime_domain(); loan_read(d) { |z| f(usize(3), z) }; finalize_domain(d)")
u("opt_ptr", "let o = Option<ptr<u8>>::None; LOOP")
u("after_sum_change", "let s = ms(x); loan_write(s) { |r| store(r, S::A) }; LOOP")
u("sum_in_arm", "let s = mr(x); match s { No => { unit }, Ok(v) => { LOOP unit }, };")
u("sum_store_arm", "let s = mr(x); loan_write(s) { |r| match r { No => { unit }, Ok(v) => { store(v@a, x); LOOP unit }, } };")
u("arr_of_sum", "let s = Array<S, 2>{S::A, S::B(x)}; LOOP")
u("swap_before", "let a = u8(1); let b = u8(2); loan_write(a) { |r| loan_write(b) { |s| swap(r, s) } }; LOOP")
u("if_before", "let a = u8(1); if (x < u8(3)) { loan_write(a) { |r| store(r, x) }; unit } else { unit }; LOOP")
u("struct_node", "match try_allocate_one<T>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let s = into_slot<T>(raw); let d = lifetime_domain(); let p = loan_read(d) { |z| initialize(s, mk(x), z) }; LOOP let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<T>(e); finalize_domain(d); deallocate(allocation, k); unit }, };")
u("sum_node", "match try_allocate_one<S>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let s = into_slot<S>(raw); let d = lifetime_domain(); let p = loan_read(d) { |z| initialize(s, S::B(x), z) }; LOOP let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<S>(e); finalize_domain(d); deallocate(allocation, k); unit }, };")
for name, text in P.items():
    (out / (name + ".nl")).write_text(text + "\n")
