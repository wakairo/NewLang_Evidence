import os
D='/tmp/w/p/'
S="struct Counter { amount: u8 }\nsum Way { Early, Later }\n"
MAIN="fn main() -> unit { let v = trial(true); assert(v == u8(%s)); let w = trial(false); assert(w == u8(%s)); unit }\n"
def dom(inner, res="seen@amount", pre="", ty="Counter", init="Counter { amount: u8(7) }", none="u8(0)", ret="u8", extra="", post=""):
    return S+extra+f"""fn trial(k: bool) -> {ret} {{
    match try_allocate_one<{ty}>() {{
        None => {{ {none} }},
        Some(first) => {{
            let OneBacking {{ allocation, raw }} = first; let a1 = allocation; let r1 = raw;
            let e1 = into_slot<{ty}>(r1);
            let life1 = lifetime_domain();
            let p1 = loan_read(life1) {{ |stable| initialize(e1, {init}, stable) }};
            {pre}
            let seen = loan_read(life1) {{ |stable|
                {inner}
            }};
            {post}
            let x1 = loan_exclusive_read(life1) {{ |ending| destroy(p1, ending) }};
            let f1 = erase_slot<{ty}>(x1);
            finalize_domain(life1);
            deallocate(a1, f1);
            {res}
        }},
    }}
}}
"""
R="read(ref_from_ptr(read, p1, stable))"
REL="let OneBacking { allocation, raw } = second; deallocate(allocation, raw);"
def al(n,s,ty="Counter"): return f"match try_allocate_one<{ty}>() {{ None => {{ {n} }}, Some(second) => {{ {s} }}, }}"
def w(n,t): open(D+n+'.nl','w').write(t)
m7=MAIN%(7,7)
w('l1-basic',dom(al(R,REL+R))+m7)
w('l1-scalar',dom(al(R,REL+R),ty="u8",init="u8(7)",res="seen")+m7)
w('l1-field',dom(al("let r = ref_from_ptr(read, p1, stable); r@amount","let r = ref_from_ptr(read, p1, stable); let s = r@amount; "+REL+" s"),res="seen")+m7)
w('l1-outer-ref',dom("let r = ref_from_ptr(read, p1, stable); "+al("read(r)",REL+"read(r)"))+m7)
w('l1-othertype',dom(al(R,REL+R,"u16"))+m7)
full="""let OneBacking { allocation, raw } = second; let e2 = into_slot<Counter>(raw); let life2 = lifetime_domain();
 let p2 = loan_read(life2) { |s2| initialize(e2, Counter { amount: u8(9) }, s2) };
 let both = loan_read(life2) { |s2| let a = read(ref_from_ptr(read, p1, stable)); let b = read(ref_from_ptr(read, p2, s2)); assert(b@amount == u8(9)); a };
 let x2 = loan_exclusive_read(life2) { |ending| destroy(p2, ending) }; let f2 = erase_slot<Counter>(x2); finalize_domain(life2); deallocate(allocation, f2); both"""
w('l1-full-second',dom(al(R,full))+m7)
w('l1-write',dom(al("let o = replace(ref_from_ptr(write, p1, stable), Counter { amount: u8(8) }); o","let o = replace(ref_from_ptr(write, p1, stable), Counter { amount: u8(8) }); "+REL+" o"))+m7)
w('l1-if-inside',dom("if (k) { "+R+" } else { "+R+" }")+m7)
w('l1-if-in-arm',dom(al(R,REL+"if (k) { "+R+" } else { "+R+" }"))+m7)
w('l1-alloc-in-if',dom("if (k) { "+al(R,REL+R)+" } else { "+R+" }")+m7)
w('l1-match-inside',dom("let m = if (k) { Way::Early } else { Way::Later }; match m { Early => { "+R+" }, Later => { "+R+" }, }")+m7)
w('l1-match-in-arm',dom(al(R,REL+"let m = if (k) { Way::Early } else { Way::Later }; match m { Early => { "+R+" }, Later => { "+R+" }, }"))+m7)
w('l1-call-alloc',dom("let z = helper(u8(3)); assert(z == u8(3)); "+R,extra="fn helper(n: u8) -> u8 { match try_allocate_one<Counter>() { None => { return n; }, Some(second) => { "+REL+" n }, } }\n")+m7)
w('l1-call-in-arm',dom(al("look(ref_from_ptr(read, p1, stable))",REL+"look(ref_from_ptr(read, p1, stable))"),res="seen",extra="fn look(r: ref<read,Counter>) -> u8 { r@amount }\n")+m7)
w('l1-bind-match',dom("let got = "+al(R,REL+R)+"; got")+m7)
w('l1-unit',dom(al("let q = "+R+"; assert(q@amount == u8(7)); unit","let q = "+R+"; "+REL+" assert(q@amount == u8(7)); unit"),res="u8(7)")+m7)
w('l1-unit-fn',dom(al("let q = "+R+"; assert(q@amount == u8(7)); unit","let q = "+R+"; "+REL+" assert(q@amount == u8(7)); unit"),res="unit",none="unit",ret="unit")+"fn main() -> unit { trial(true); unit }\n")
# main-direct
t=dom(al(R,REL+R),none="unit",ret="unit",res="assert(seen@amount == u8(7)); unit").replace("fn trial(k: bool) -> unit","fn main() -> unit"); w('l1-main',t)
# after-loan IF return
w('l1-return-after',dom(al(R,REL+R),post="")+m7)
# lexical loans
def lex(loan,n,s,res="seen",root="let c = u8(7);",ty="u8"):
    return S+f"fn trial(k: bool) -> u8 {{ {root} let seen = {loan} {al(n,s)} }}; {res} }}\n"
w('lx-read-u8',lex("loan_read(c) { |h|","read(h)",REL+"read(h)")+m7)
w('lx-write-u8',lex("loan_write(c) { |h|","replace(h, u8(9))",REL+"replace(h, u8(9))",res="assert(c == u8(9)); seen")+m7)
w('lx-read-struct',lex("loan_read(c) { |h|","h@amount",REL+"h@amount",root="let c = Counter { amount: u8(7) };")+m7)
w('lx-read-sum',S+"fn trial(k: bool) -> u8 { let c = Way::Later; let seen = loan_read(c) { |h| "+al("match h { Early => { u8(1) }, Later => { u8(7) }, }",REL+"match h { Early => { u8(1) }, Later => { u8(7) }, }")+" }; seen }\n"+m7)
w('lx-formal',S+"fn body(h: ref<read,u8>) -> u8 { "+al("read(h)",REL+"read(h)")+" }\nfn trial(k: bool) -> u8 { let c = u8(7); let s = loan_read(c) { |h| body(h) }; s }\n"+m7)
w('lx-formal-return',S+"fn body(h: ref<read,u8>) -> u8 { "+al("return read(h);",REL+"read(h)")+" }\nfn trial(k: bool) -> u8 { let c = u8(7); let s = loan_read(c) { |h| body(h) }; s }\n"+m7)
w('lx-formal-struct',S+"fn body(h: ref<read,Counter>) -> u8 { "+al("return h@amount;",REL+"h@amount")+" }\nfn trial(k: bool) -> u8 { let c = Counter { amount: u8(7) }; let s = loan_read(c) { |h| body(h) }; s }\n"+m7)
w('lx-formal-write',S+"fn body(h: ref<write,u8>) -> u8 { "+al("replace(h, u8(9))",REL+"replace(h, u8(9))")+" }\nfn trial(k: bool) -> u8 { let c = u8(7); let s = loan_write(c) { |h| body(h) }; assert(c == u8(9)); s }\n"+m7)
w('lx-if',S+"fn trial(k: bool) -> u8 { let c = u8(7); let s = loan_read(c) { |h| if (k) { read(h) } else { read(h) } }; s }\n"+m7)
w('lx-match',S+"fn trial(k: bool) -> u8 { let c = u8(7); let m = if (k) { Way::Early } else { Way::Later }; let s = loan_read(c) { |h| match m { Early => { read(h) }, Later => { read(h) }, } }; s }\n"+m7)
w('left-if-match',S+"fn trial(k: bool) -> u8 { let c = u8(7); let m = if (k) { Way::Early } else { Way::Later }; match m { Early => { c }, Later => { c }, } }\n"+m7)
w('lx-match-write',S+"fn trial(k: bool) -> u8 { let c = u8(7); let m = if (k) { Way::Early } else { Way::Later }; let s = loan_write(c) { |h| match m { Early => { replace(h, u8(2)) }, Later => { replace(h, u8(2)) }, } }; s }\n"+m7)
w('fx-match-write',S+"fn trial(k: bool) -> u8 { let c = u8(7); let m = if (k) { Way::Early } else { Way::Later }; let s = loan_write(c) { |h| f(h, m) }; s }\nfn f(h: ref<write,u8>, m: Way) -> u8 { match m { Early => { replace(h, u8(2)) }, Later => { replace(h, u8(2)) }, } }\n"+m7)
w('l1-call-in-arm',dom(al("look(ref_from_ptr(read, p1, stable))",REL+"look(ref_from_ptr(read, p1, stable))"),res="seen",extra="fn look(r: ref<read,Counter>) -> u8 { read(r@amount) }\n")+m7)
w('l1-field',dom(al("let r = ref_from_ptr(read, p1, stable); read(r@amount)","let r = ref_from_ptr(read, p1, stable); let s = read(r@amount); "+REL+" s"),res="seen")+m7)
w('lx-read-struct',lex("loan_read(c) { |h|","read(h@amount)",REL+"read(h@amount)",root="let c = Counter { amount: u8(7) };")+m7)
w('lx-formal-struct',S+"fn body(h: ref<read,Counter>) -> u8 { "+al("return read(h@amount);",REL+"read(h@amount)")+" }\nfn trial(k: bool) -> u8 { let c = Counter { amount: u8(7) }; let s = loan_read(c) { |h| body(h) }; s }\n"+m7)
w('lx-formal-struct-value',S+"fn body(h: ref<read,Counter>) -> u8 { "+al("read(h@amount)",REL+"read(h@amount)")+" }\nfn trial(k: bool) -> u8 { let c = Counter { amount: u8(7) }; let s = loan_read(c) { |h| body(h) }; s }\n"+m7)
# left sides
t=dom("let kept = "+R+"; "+al("kept",REL+"kept"),none="unit",ret="unit",res="assert(seen@amount == u8(7)); unit").replace("fn trial(k: bool) -> unit","fn main() -> unit"); w('L-main',t)
t=dom("unit",none="unit",ret="unit",res="unit",pre=al("unit",REL+"unit")+";").replace("fn trial(k: bool) -> unit","fn main() -> unit"); w('L-main-unit',t)
W="let o = loan_write(c) { |h| replace(h, u8(9)) };"
w('L-write-outer',S+"fn trial(k: bool) -> u8 { let c = u8(7); let s = "+al(W+" o",REL+W+" o")+"; assert(c == u8(9)); s }\n"+m7)
w('L-write-outer-struct',S+"fn trial(k: bool) -> u8 { let c = Counter { amount: u8(7) }; let s = "+al(W.replace('(c)','(c@amount)')+" o",REL+W.replace('(c)','(c@amount)')+" o")+"; assert(c@amount == u8(9)); s }\n"+m7)
w('L-write-prior',dom(R,res="u8(7)",pre="let gg = "+al("loan_write(life1) { |s| unit }",REL+"loan_write(life1) { |s| unit }")+";")+m7)
P="loan_read(life1) { |s| replace(ref_from_ptr(write, p1, s), Counter { amount: u8(7) }) }"
w('L-write-prior-dom',dom(R,pre="let gg = "+al(P,REL+P)+";")+m7)
P=P.replace("loan_read(life1) { |s| replace","loan_read(life1) { |s| store")
w('L-store-prior-unit',dom(R,pre=al(P+"; unit",REL+P+"; unit")+";")+m7)
w('L-read-u8-in-arm',S+"fn trial(k: bool) -> u8 { let c = u8(7); "+al("loan_read(c) { |h| read(h) }",REL+"loan_read(c) { |h| read(h) }")+" }\n"+m7)
w('L-read-struct-in-arm',S+"fn trial(k: bool) -> u8 { let c = Counter { amount: u8(7) }; "+al("loan_read(c) { |h| read(h@amount) }",REL+"loan_read(c) { |h| read(h@amount) }")+" }\n"+m7)
w('L-value-in-arm',S+"fn trial(k: bool) -> u8 { let c = u8(7); "+al("c",REL+"c")+" }\n"+m7)
w('L-match-in-arm',S+"fn trial(k: bool) -> u8 { let c = u8(7); "+al("c",REL+"let m = if (k) { Way::Early } else { Way::Later }; match m { Early => { c }, Later => { c }, }")+" }\n"+m7)
w('L-two-seq',S+"fn trial(k: bool) -> u8 { let c = u8(7); let a = "+al("c",REL+"c")+"; let b = "+al("c",REL+"c")+"; b }\n"+m7)
w('L-alloc-in-if',S+"fn trial(k: bool) -> u8 { let c = u8(7); if (k) { "+al("c",REL+"c")+" } else { c } }\n"+m7)
w('L-alloc-in-match',S+"fn trial(k: bool) -> u8 { let c = u8(7); let m = if (k) { Way::Early } else { Way::Later }; match m { Early => { "+al("c",REL+"c")+" }, Later => { c }, } }\n"+m7)
