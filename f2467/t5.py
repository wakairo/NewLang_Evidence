from lib import *
exec(open('t3.py').read().split("for total")[0].replace("from lib import *",""))
C={}
EN="finalize_domain(life)\n"
LP=lambda b,n=2:f"loop (i = u8(0)) {{ if (i < u8({n})) {{ {b} continue(i + u8(1)); }} else {{ break unit; }} }};\n"
insfn=fns
use="assert(v == u32(0));\n"
S=lambda x:L%x
insr="loan_read(life) { |s| ins(pick, a, b, s) };"
C['loop-ins-stale']=prog(fns,LP(insr)+end('b')+FOL%'a'+use+end('a')+EN)
C['loop-ins-ok']=prog(fns,LP(insr)+CUT0+end('b')+FOL%'a'+use+end('a')+EN) if (CUT0:="loan_read(life) { |s| link(a, Option<ptr<Node>>::None, s) };\n") else 0
# function whose loop returns early after a conditional write
f="fn lr(on: bool, p: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { loop (i = u8(0)) { if (i < u8(2)) { if (on) { link(p, Option<ptr<Node>>::Some(q), s); return unit; } else { unit }; continue(i + u8(1)); } else { break unit; } }; unit }\n"
C['loopret-stale']=prog(fns+f,"loan_read(life) { |s| lr(pick, a, b, s) };\n"+end('b')+FOL%'a'+use+end('a')+EN)
C['loopret-mark']=prog(fns+f,"odd(Option<u8>::None);\nloan_read(life) { |s| lr(pick, a, b, s) };\n"+end('b')+FOL%'a'+use+end('a')+EN)
# impossible arms hiding / carrying errors
KN="let z = Option<u8>::None;\n"
C['imp-arm-stale-inside']=prog(fns,insr+KN+end('b')+"match z { None => { unit }, Some(q) => { loan_read(life) { |s| link(b, Option<ptr<Node>>::None, s) } }, };\n"+end('a')+EN)
C['imp-arm-then-real']=prog(fns,insr+KN+end('b')+"match z { Some(q) => { unit }, None => { loan_read(life) { |s| link(b, Option<ptr<Node>>::None, s) } }, };\n"+end('a')+EN)
odd2="fn od(o: Option<u8>, p: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { match o { %s }; unit }\n"
for nm,arms in {'ret-in-none':"None => { link(p, Option<ptr<Node>>::Some(q), s); return unit; }, Some(z) => { unit },",'ret-in-some':"None => { link(p, Option<ptr<Node>>::Some(q), s) }, Some(z) => { return unit; },"}.items():
  for val in ("Option<u8>::None","Option<u8>::Some(u8(1))","choice(pick)"):
    ch="fn choice(on: bool) -> Option<u8> { if (on) { Option<u8>::Some(u8(1)) } else { Option<u8>::None } }\n"
    C[f'{nm}-{val[-9:]}']=prog(fns+ch+odd2%arms,insr+"let vv = "+val+"; loan_read(life) { |s| od(vv, a, b, s) };\n"+end('b')+FOL%'a'+end('a')+EN)
# correlation through link variant itself
C['linkarm']=prog(fns,insr+"let m0 = loan_read(life) { |s| next(a, s) };\n"+"loan_read(life) { |s| link(a, Option<ptr<Node>>::None, s) };\n"+end('b')+"let v = match m0 { None => { u32(0) }, Some(t) => { loan_read(life) { |s| key(t, s) } }, }; assert(v == u32(0));\n"+end('a')+EN)
# replace returning the old link
C['oldlink']=prog(fns,insr+"let m0 = loan_read(life) { |s| let r = ref_from_ptr(write, a, s); replace(r@next, Option<ptr<Node>>::None) };\n"+end('b')+"let v = match m0 { None => { u32(0) }, Some(t) => { loan_read(life) { |s| key(t, s) } }, }; assert(v == u32(0));\n"+end('a')+EN)
# ref to chosen target kept while ending
C['ref-escape']=prog(fns,"let p = if (pick) { a } else { b };\nlet r = loan_read(life) { |s| ref_from_ptr(read, p, s) };\n"+end('b')+end('a')+EN)
C['ref-block']=prog(fns,"let p = if (pick) { a } else { b };\nloan_read(life) { |s| let r = ref_from_ptr(read, p, s); "+end('a').strip()+" unit };\n"+end('b')+EN)
# two domains
two=lambda body: prog(fns,"let d2 = lifetime_domain();\n"+body).replace("let b = loan_read(life)","let b = loan_read(d2)").replace("let d2 = lifetime_domain();\n","").replace("let life = lifetime_domain();","let life = lifetime_domain(); let d2 = lifetime_domain();")
C['2dom-ok']=two(end('b','d2')+end('a')+"finalize_domain(d2); "+EN)
C['2dom-choose-read']=two("let p = if (pick) { a } else { b };\nlet k = loan_read(life) { |s| key(p, s) };\n"+end('b','d2')+end('a')+"finalize_domain(d2); "+EN)
C['2dom-nested']=two("let p = if (pick) { a } else { b };\nloan_read(life) { |s| let kk = key(a, s); "+end('b','d2').strip()+" unit };\nlet k = loan_read(life) { |s| key(p, s) };\n"+end('a')+"finalize_domain(d2); "+EN)
C['2dom-final-early']=two("loan_read(life) { |s| ins(pick, a, b, s) };\n"+end('b','d2')+"finalize_domain(d2);\n"+FOL%'a'+use+end('a')+EN)
C['2dom-swap-choice']=two("let which = pick; let Pair2 { x, y } = sw(pick, life, d2);\n").replace("fn main","struct Pair2 { x: LifetimeDomain, y: LifetimeDomain }\nfn sw(on: bool, x: LifetimeDomain, y: LifetimeDomain) -> Pair2 { if (on) { Pair2 { x: x, y: y } } else { Pair2 { x: y, y: x } } }\nfn main").rstrip()[:-1]+end('b','y')+end('a','x')+"finalize_domain(y); finalize_domain(x)\n}\n"
go(C)
