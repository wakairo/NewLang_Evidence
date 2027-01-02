import itertools,sys
HEAD="""struct N { v: usize, k: u8 }
struct T { y: ptr<N>, a: Allocation, d: LifetimeDomain }
sum M { Got(T), No }
fn done(o: T) -> unit { let T { y, a, d } = o; let e = loan_exclusive_read(d) { |x| destroy(y, x) };
    let w = erase_slot<N>(e); deallocate(a, w); finalize_domain(d) }
fn make(v: usize) -> M { match try_allocate_one<N>() { None => { M::No }, Some(g) => {
    let OneBacking { allocation, raw } = g; let d = lifetime_domain(); let p = into_slot<N>(raw);
    let y = loan_read(d) { |s| initialize(p, N { v: v, k: u8(2) }, s) };
    M::Got(T { y: y, a: allocation, d: d }) }, } }
fn weak(o: T) -> T { let T { y, a, d } = o; let z = loan_read(d) { |s| let q = ref_from_ptr(read, y, s); ptr_from_ref(q) }; T { y: z, a: a, d: d } }
"""
ARR="match try_heap_array<u8>(usize(8)) { None => { done(t); u8(0) }, Some(h) => { %s let z = loan_read(h) { |q| let s = array_span(q); read(element(s, %s)) }; release_heap(h); done(t); z }, }"
def go(pre,body): return HEAD+pre+"export(c) fn go(n: usize, c: bool) -> u8 { match make(usize(1)) { No => { u8(0) }, Got(o0) => { "+body+" }, } }\nfn main() -> unit { let a = go(usize(0), true); let b = go(usize(1), false); let e = go(usize(2), true); let f = go(usize(3), false); unit }\n"
P={}
TAKE="let T { y: y2, a: a2, d: d2 } = %s; "
GETV=TAKE+"let x = loan_read(d2) { |s| let r = ref_from_ptr(read, y2, s); read(r@v) }; let t = T { y: y2, a: a2, d: d2 }; "
WR=TAKE+"let x = loan_read(d2) { |s| let r = ref_from_ptr(write, y2, s); store(r@k, u8(4)) }; let t = T { y: y2, a: a2, d: d2 }; done(t); u8(1)"
LOOP="let w = loop (o = o0, i = usize(0)) { if (i < n) { match make(usize(%s)) { Got(m) => { done(o); continue(m, i + usize(1)); }, No => { break o; }, } } else { break o; } }; "
for v,g in ((2,"ok"),(200,"BAD")):
    # content fact after the loop
    P[f"content_after_loop_{g}"]=go("",LOOP%v+GETV%"w"+ARR%("","x"))
    # content fact through each kind of join
    E=f"match make(usize({v})) {{ No => {{ %s }}, Got(m) => {{ done(o0); %s }}, }}"
    P[f"content_if_{g}"]=go("",f"let w = if (c) {{ {E%('o0','m')} }} else {{ o0 }}; "+GETV%"w"+ARR%("","x"))
    P[f"content_ret_{g}"]=go(f"fn pick(o0: T, c: bool) -> T {{ if (c) {{ match make(usize({v})) {{ No => {{ return o0; }}, Got(m) => {{ done(o0); return m; }}, }} }} else {{ unit }}; o0 }}\n","let w = pick(o0, c); "+GETV%"w"+ARR%("","x"))
    # nested replacing loops
    P[f"content_nested_{g}"]=go("","let w = loop (p = o0, j = usize(0)) { if (j < n) { let u = loop (o = p, i = usize(0)) { if (i < n) { match make(usize(%d)) { Got(m) => { done(o); continue(m, i + usize(1)); }, No => { break o; }, } } else { break o; } }; continue(u, j + usize(1)); } else { break p; } }; "%v+GETV%"w"+ARR%("","x"))
    # a number carried beside the owner, tested through the owner
    kk="x0" if g=="ok" else "k"
    P[f"relation_number_{g}"]=go("","let w = loop (o = o0, i = usize(0), k = usize(1)) { if (i < n) { match make(usize(3)) { Got(m) => { done(o); continue(m, i + usize(1), usize(%d)); }, No => { break Pr { t: o, k: k }; }, } } else { break Pr { t: o, k: k }; } }; let Pr { t: w1, k } = w; "%(3 if g=="ok" else 200)+GETV%"w1"+ARR%("","k")) .replace("sum M {","struct Pr { t: T, k: usize }\nsum M {")
    # write inside the loop after replacing
    P[f"content_grow_{g}"]=go("","let w = loop (o = o0, i = usize(0)) { if (i < n) { let T { y, a, d } = o; loan_read(d) { |s| let r = ref_from_ptr(write, y, s); store(r@v, usize(%d)) }; continue(T { y: y, a: a, d: d }, i + usize(1)); } else { break o; } }; "%v+GETV%"w"+ARR%("","x"))
# rights
for g in("ok","BAD"):
    s="o0" if g=="ok" else "weak(o0)"; m2="m" if g=="ok" else "weak(m)"
    P[f"right_loop_{g}"]=go("",f"let o1 = {s}; "+(LOOP%2).replace("o = o0","o = o1")+WR%"w")
    P[f"right_ret_{g}"]=go(f"fn pick(o0: T, c: bool) -> T {{ if (c) {{ match make(usize(2)) {{ No => {{ return o0; }}, Got(m) => {{ done(o0); return {m2}; }}, }} }} else {{ unit }}; o0 }}\n","let w = pick(o0, c); "+WR%"w")
    P[f"right_match_{g}"]=go("",f"let w = match make(usize(2)) {{ No => {{ o0 }}, Got(m) => {{ done(o0); {m2} }}, }}; "+WR%"w")
    P[f"right_break_{g}"]=go("",f"let w = loop (i = usize(0)) {{ if (i < n) {{ match make(usize(2)) {{ No => {{ break o0; }}, Got(m) => {{ done(o0); break {m2}; }}, }} }} else {{ break o0; }} }}; "+WR%"w")
    P[f"right_swap_{g}"]=go("",f"match make(usize(2)) {{ No => {{ done(o0); u8(0) }}, Got(m0) => {{ let b0 = {m2.replace('m','m0') if g=='ok' else 'weak(m0)'}; let w = loop (a = o0, b = b0, i = usize(0)) {{ if (i < n) {{ continue(b, a, i + usize(1)); }} else {{ done(b); break a; }} }}; "+WR%"w"+" }, }")
    P[f"right_domain_nested_{g}"]=go(f"fn turn(o: T, n: usize) -> T {{ loop (q = o, i = usize(0)) {{ if (i < n) {{ match make(usize(2)) {{ Got(m) => {{ done(q); continue({m2}, i + usize(1)); }}, No => {{ break q; }}, }} }} else {{ break q; }} }} }}\n","let w0 = turn(o0, n); let w = turn(w0, n); "+WR%"w")
# pointer taken before
for g in("ok","BAD"):
    rep="continue(o, i + usize(1));" if g=="ok" else "match make(usize(2)) { Got(m) => { done(o); continue(m, i + usize(1)); }, No => { break o; }, }"
    P[f"oldptr_loop_{g}"]=go("",f"let T {{ y, a, d }} = o0; let w = loop (o = T {{ y: y, a: a, d: d }}, i = usize(0)) {{ if (i < n) {{ {rep} }} else {{ break o; }} }}; "+TAKE%"w"+"let x = loan_read(d2) { |s| let r = ref_from_ptr(read, y, s); read(r@k) }; done(T { y: y2, a: a2, d: d2 }); x")
for k,v in P.items(): open(f"own/{k}.nl","w").write(v)
