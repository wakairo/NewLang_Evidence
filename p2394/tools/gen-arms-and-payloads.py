D='/tmp/w/q/'
def w(n,t): open(D+n+'.nl','w').write(t)
P="struct Pair { a: u8, b: u8 }\nsum In { Lo, Hi(u8) }\nsum S { None0, One(u8), Two(Pair), Three(In), Four(usize) }\n"
def main(kind, calls, wr=False):
    b=''
    for i,(c,e) in enumerate(calls):
        b+=f"    let s{i} = {c}; let v{i} = loan_{'write' if wr else 'read'}(s{i}) {{ |r| f(r) }}; assert(v{i} == u8({e}));\n"
    return "fn main() -> unit {\n"+b+"    unit\n}\n"
C=[("S::None0",0),("S::One(u8(5))",5),("S::Two(Pair { a: u8(6), b: u8(7) })",13),("S::Three(In::Hi(u8(8)))",8),("S::Four(usize(9))",9)]
# line 3 read: direct vs helper
direct="fn f(r: ref<read,S>) -> u8 { match r { None0 => { u8(0) }, One(p) => { read(p) }, Two(p) => { let x = p@a; let y = p@b; let xx = read(x); u8(13) }, Three(p) => { match p { Lo => { u8(1) }, Hi(q) => { read(q) }, } }, Four(p) => { let n = read(p); if (n == usize(9)) { u8(9) } else { u8(1) } }, } }\n"
helper="""fn h1(p: ref<read,u8>) -> u8 { read(p) }
fn h2(p: ref<read,Pair>) -> u8 { let x = p@a; let y = p@b; let xx = read(x); u8(13) }
fn h3(p: ref<read,In>) -> u8 { match p { Lo => { u8(1) }, Hi(q) => { read(q) }, } }
fn h4(p: ref<read,usize>) -> u8 { let n = read(p); if (n == usize(9)) { u8(9) } else { u8(1) } }
fn f(r: ref<read,S>) -> u8 { match r { None0 => { u8(0) }, One(p) => { h1(p) }, Two(p) => { h2(p) }, Three(p) => { h3(p) }, Four(p) => { h4(p) }, } }
"""
def three(n,d,h,calls=C,wr=False,pre=P):
    w('t3-'+n+'-L',pre+d+main('',calls,wr)); w('t3-'+n+'-R',pre+h+main('',calls,wr))
three('read',direct,helper)
one="fn f(r: ref<%s,S>) -> u8 { match r { None0 => { u8(0) }, One(p) => { %s }, Two(p) => { %s }, Three(p) => { %s }, Four(p) => { %s }, } }\n"
Z="u8(1)"; 
def var(n,i,d,h,calls,wr=False,extra=''):
    a=[Z]*4; a[i]=d; b=[Z]*4; b[i]="h(p)"
    m='write' if wr else 'read'; T=['u8','Pair','In','usize'][i]
    L=P+extra+one%((m,)+tuple(a)); R=P+extra+f"fn h(p: ref<{m},{T}>) -> u8 {{ {d} }}\n"+one%((m,)+tuple(b))
    chk=main('',calls,wr); w('t3-'+n+'-L',L+chk); w('t3-'+n+'-R',R+chk)
c1=[C[0],C[1]]; c2=[C[0],("S::Two(Pair { a: u8(6), b: u8(7) })",7)]; c3=[C[0],C[3],("S::Three(In::Lo)",1)]
var('scalar',0,"read(p)",'',c1)
var('scalar-copyref',0,"let q = p; read(q)",'',c1)
var('scalar-twice',0,"let x = read(p); let y = read(p); assert(x == y); y",'',c1)
var('scalar-if-return',0,"let x = read(p); if (x == u8(5)) { return u8(5); } else { unit }; u8(77)",'',c1)
var('field-b',1,"p@b" if 0 else "read(p@b)",'',c2)
var('struct-val',1,"let x = read(p); x@b",'',c2)
var('nested-match',2,"match p { Lo => { u8(1) }, Hi(q) => { read(q) }, }",'',c3)
var('nested-value',2,"let x = read(p); match x { Lo => { u8(1) }, Hi(q) => { q }, }",'',c3)
var('nested-return',2,"match p { Lo => { return u8(1); }, Hi(q) => { let z = read(q); z }, }",'',c3)
var('w-replace',0,"replace(p, u8(50))",'',c1,True)
var('w-store',0,"store(p, u8(50)); read(p)",'',[C[0],("S::One(u8(5))",50)],True)
var('w-field',1,"replace(p@b, u8(50))",'',c2,True)
var('w-struct',1,"let o = replace(p, Pair { a: u8(1), b: u8(2) }); o@b",'',c2,True)
var('w-nested',2,"let o = replace(p, In::Lo); match o { Lo => { u8(1) }, Hi(q) => { q }, }",'',c3,True)
var('w-nested-inner',2,"match p { Lo => { u8(1) }, Hi(q) => { replace(q, u8(70)) }, }",'',c3,True)
var('w-if',0,"let x = read(p); if (x == u8(5)) { replace(p, u8(51)) } else { u8(0) }",'',c1,True)
var('w-match-other',0,"let x = replace(p, u8(9)); let y = read(p); assert(y == u8(9)); x",'',c1,True)
# observed after
obs="""fn main() -> unit { let s = S::One(u8(5)); let t = S::One(u8(60)); let a = loan_write(s) { |r| f(r) }; assert(a == u8(5));
 let b = loan_read(s) { |r| g(r) }; let c = loan_read(t) { |r| g(r) }; assert(b == u8(50)); assert(c == u8(60)); unit }
"""
g="fn g(r: ref<read,S>) -> u8 { match r { None0 => { u8(0) }, One(p) => { read(p) }, Two(_) => { u8(1) }, Three(_) => { u8(1) }, Four(_) => { u8(1) }, } }\n"
f="fn f(r: ref<write,S>) -> u8 { match r { None0 => { u8(0) }, One(p) => { %s }, Two(_) => { u8(1) }, Three(_) => { u8(1) }, Four(_) => { u8(1) }, } }\n"
w('t3-observe-L',P+g+f%"replace(p, u8(50))"+obs)
w('t3-observe-R',P+g+"fn h(p: ref<write,u8>) -> u8 { replace(p, u8(50)) }\n"+f%"h(p)"+obs)
w('t3-observe-chain-R',P+g+"fn k(p: ref<write,u8>, v: u8) -> u8 { replace(p, v) }\nfn h(p: ref<write,u8>) -> u8 { k(p, u8(50)) }\n"+f%"h(p)"+obs)
# weakening
w('t3-weak-R',P+"fn h(p: ref<read,u8>) -> u8 { read(p) }\n"+f%"h(p)"+main('',c1,True))
w('t3-weak-struct-R',P+"fn h(p: ref<read,Pair>) -> u8 { read(p@b) }\n"+(one%('write','u8(1)','h(p)','u8(1)','u8(1)'))+main('',c2,True))
w('t3-weak-scalar-lexical-L',"fn h(p: ref<read,u8>) -> u8 { read(p) }\nfn main() -> unit { let x = u8(5); let y = loan_write(x) { |p| h(p) }; assert(y == u8(5)); unit }\n")
w('t3-inmain-L',P+"fn main() -> unit { let s = S::One(u8(5)); let y = loan_read(s) { |r| match r { None0 => { u8(0) }, One(p) => { read(p) }, Two(_) => { u8(1) }, Three(_) => { u8(1) }, Four(_) => { u8(1) }, } }; assert(y == u8(5)); unit }\n")
w('t3-inmain-R',P+"fn h(p: ref<read,u8>) -> u8 { read(p) }\nfn main() -> unit { let s = S::One(u8(5)); let y = loan_read(s) { |r| match r { None0 => { u8(0) }, One(p) => { h(p) }, Two(_) => { u8(1) }, Three(_) => { u8(1) }, Four(_) => { u8(1) }, } }; assert(y == u8(5)); unit }\n")
w('t3-result-struct-R',P+"fn h(p: ref<read,Pair>) -> Pair { read(p) }\n"+(one%('read','u8(1)','let z = h(p); z@b','u8(1)','u8(1)'))+main('',c2))
w('t3-extra-args-R',P+"fn h(k: u8, p: ref<read,u8>, q: Pair) -> u8 { let z = read(p); if (z == k) { q@a } else { q@b } }\n"+(one%('read','h(u8(5), p, Pair { a: u8(5), b: u8(6) })','u8(1)','u8(1)','u8(1)'))+main('',c1))
w('t3-two-refs-R',P+"fn h(p: ref<read,u8>, q: ref<read,u8>) -> u8 { let z = read(p); let y = read(q); assert(z == y); z }\n"+(one%('read','h(p, p)','u8(1)','u8(1)','u8(1)'))+main('',c1))
w('t3-loop-L',P+(one%('read','loop (i = usize(0)) { if (i < usize(3)) { continue(i + usize(1)); } else { break read(p); } }','u8(1)','u8(1)','u8(1)'))+main('',c1))
# line 2
def two(n,body,calls,sig="r",wr=False,pre=P,arg=""):
    # value / borrowed from one body text; READ(p) marks payload read
    import re
    v=re.sub(r"READ\((\w+)\)",r"\1",body); b=re.sub(r"READ\((\w+)\)",r"read(\1)",body)
    m=''
    for i,(c,e) in enumerate(calls): m+=f"    let s{i} = {c}; let v{i} = g(s{i}{arg}); assert(v{i} == u8({e}));\n"
    mm="fn main() -> unit {\n"+m+"    unit\n}\n"
    extra=", k: u8" if arg else ""; pas=", k" if arg else ""
    w('t2-'+n+'-L',pre+f"fn g(r: S{extra}) -> u8 {{ {v} }}\n"+mm)
    w('t2-'+n+'-R',pre+f"fn f(r: ref<read,S>{extra}) -> u8 {{ {b} }}\nfn g(s: S{extra}) -> u8 {{ loan_read(s) {{ |r| f(r{pas}) }} }}\n"+mm)
T="Two(p) => { u8(2) }, Three(p) => { u8(3) }, Four(p) => { u8(4) }, }"
cc=[("S::None0",9),("S::One(u8(5))",5),("S::Four(usize(9))",4)]
two('ret1',"match r { None0 => { return u8(9); }, One(p) => { READ(p) }, "+T,cc)
two('ret-first-stmt',"let z = match r { None0 => { return u8(9); }, One(p) => { READ(p) }, "+T+"; z",cc)
two('ret-all',"match r { None0 => { return u8(9); }, One(p) => { let v = READ(p); return v; }, "+T.replace("{ u8","{ return u8").replace(") }",");}"),cc)
two('ret-cond',"let z = match r { None0 => { u8(9) }, One(p) => { let v = READ(p); if (v == u8(5)) { return u8(5); } else { unit }; u8(90) }, "+T+"; z",cc+[("S::One(u8(6))",90)])
two('ret-cond-payload',"match r { None0 => { u8(9) }, One(p) => { let v = READ(p); if (v == u8(5)) { return v; } else { u8(1) } }, "+T,cc+[("S::One(u8(6))",1)])
two('one-normal',"let z = match r { None0 => { return u8(9); }, One(p) => { READ(p) }, "+T.replace("{ u8","{ return u8").replace(") }",");}")+"; z",cc)
two('after',"let z = match r { None0 => { return u8(9); }, One(p) => { READ(p) }, "+T+"; if (z == u8(5)) { return u8(5); } else { unit }; u8(4)",cc)
two('nested',"match r { None0 => { return u8(9); }, One(p) => { READ(p) }, Two(p) => { u8(2) }, Three(p) => { match p { Lo => { return u8(30); }, Hi(q) => { READ(q) }, } }, Four(p) => { u8(4) }, }",cc+[("S::Three(In::Lo)",30),("S::Three(In::Hi(u8(31)))",31)])
two('loop-break',"loop (i = usize(0)) { match r { None0 => { break u8(9); }, One(p) => { let v = READ(p); if (i < usize(2)) { continue(i + usize(1)); } else { break v; } }, "+T.replace("{ u8","{ break u8").replace(") }",");}")+" }",cc)
two('loop-normal-arm',"loop (i = usize(0)) { let z = match r { None0 => { break u8(9); }, One(p) => { READ(p) }, "+T+"; if (i < usize(2)) { continue(i + usize(1)); } else { break z; } }",cc)
two('loop-in-arm',"match r { None0 => { u8(9) }, One(p) => { let v = READ(p); loop (i = usize(0)) { if (i < usize(2)) { continue(i + usize(1)); } else { break v; } } }, "+T,cc)
two('loop-in-arm-ret',"match r { None0 => { return u8(9); }, One(p) => { let v = READ(p); let q = loop (i = usize(0)) { if (i < usize(2)) { continue(i + usize(1)); } else { break v; } }; return q; }, "+T,cc)
two('product-ret',"let z = match r { None0 => { return u8(9); }, One(p) => { let v = READ(p); Pair { a: v, b: v } }, Two(p) => { return u8(2); }, Three(p) => { return u8(3); }, Four(p) => { return u8(4); }, }; z@a",cc)
# with write to another place in arms + return
wr="""fn X(w: ref<write,u8>, r: %s) -> u8 { let z = match r { None0 => { return u8(9); }, One(p) => { let v = %s; let o = replace(w, v); o }, Two(p) => { let o = replace(w, u8(2)); o }, Three(p) => { let o = replace(w, u8(3)); return u8(3); }, Four(p) => { let o = replace(w, u8(4)); o }, }; z }
"""
ma="fn main() -> unit { "+''.join(f"let c{i} = u8(100); let s{i} = {c}; let v{i} = loan_write(c{i}) {{ |w| g(w, s{i}) }}; assert(v{i} == u8({e})); assert(c{i} == u8({q})); " for i,(c,e,q) in enumerate([("S::None0",9,100),("S::One(u8(5))",100,5),("S::Three(In::Lo)",3,3),("S::Four(usize(1))",100,4)]))+"unit }\n"
w('t2-write-L',P+(wr%("S","p")).replace(" X("," g(")+ma)
w('t2-write-R',P+(wr%("ref<read,S>","read(p)")).replace(" X("," f(")+"fn g(w: ref<write,u8>, s: S) -> u8 { loan_read(s) { |r| f(w, r) } }\n"+ma)
# write to borrowed sum + return (no value counterpart)
ws="fn f(r: ref<write,S>, k: bool) -> u8 { let z = match r { None0 => { return u8(9); }, One(p) => { let o = replace(p, u8(50)); if (k) { return o; } else { unit }; u8(1) }, "+T+"; z }\n"
w('t2-writesum-R',P+g+ws+"""fn main() -> unit { let s = S::One(u8(5)); let a = loan_write(s) { |r| f(r, true) }; assert(a == u8(5)); let b = loan_read(s) { |r| g(r) }; assert(b == u8(50));
 let t = S::One(u8(6)); let c = loan_write(t) { |r| f(r, false) }; assert(c == u8(1)); let d = loan_read(t) { |r| g(r) }; assert(d == u8(50));
 let n = S::None0; let e = loan_write(n) { |r| f(r, false) }; assert(e == u8(9)); let h = loan_read(n) { |r| g(r) }; assert(h == u8(0)); unit }
""")
