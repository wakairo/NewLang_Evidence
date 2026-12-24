"""Where the conditional insertion sits: does splitting only the rest of the enclosing block reach the later remque?"""
import spec,sys
from spec import *
P='/home/user/w/advisor-probes/compiler-3205cd0/musl/t2_condins_ok.nl'
s=open(P).read()
I="if (c0) { loan_read(life) { |s| insque(b, Option<ptr<Node>>::Some(a), s) } } else { unit };"
assert s.count(I)==1
R="let r = loan_read(life) { |s| remque(b, s) };"; assert s.count(R)==1
H="fn maybe(on: bool, e: ptr<Node>, p: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { if (on) { insque(e, Option<ptr<Node>>::Some(p), s) } else { unit } }\n"
H2=H+"fn outer(on: bool, e: ptr<Node>, p: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { maybe(on, e, p, s) }\n"
E="fn maybe(on: bool, e: ptr<Node>, p: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { if (on) { insque(e, Option<ptr<Node>>::Some(p), s); return unit; } else { unit }; unit }\n"
fn=lambda h,c:(s.replace('fn pickc()',h+'fn pickc()').replace(I,f"loan_read(life) {{ |s| {c}(c0, b, a, s) }};"))
V={'same block':s,
 'inside the loan block':s.replace(I,"loan_read(life) { |s| if (c0) { insque(b, Option<ptr<Node>>::Some(a), s) } else { unit } };"),
 'inside an inner block':s.replace(I,"{ let z = "+I+" unit };"),
 'helper':fn(H,'maybe'),'helper of a helper':fn(H2,'outer'),'helper, early return':fn(E,'maybe')}
bad={'BAD no remque':lambda t:t.replace(R,"let r = unit;"),'BAD remque(c)':lambda t:t.replace('remque(b, s)','remque(c, s)'),
 'BAD b.prev cleared':lambda t:t.replace(R,"let cut = loan_read(life) { |s| let w = ref_from_ptr(write, b, s); replace(w@prev, Option<ptr<Node>>::None) }; "+R)}
def show(n,t):
    r={}
    for tag in('base','proto'): spec.N=f'/home/user/w/{tag}/build/newlangc'; r[tag]=run(t)
    spec.N='/home/user/w/base/build/newlangc'
    td=taildup(t); print(f"{n} | now: {r['base']} | field candidates: {r['proto']} | rest of the block split: {run(td)} | worlds: {run(specialise(t,[1]))} / {run(specialise(t,[0]))}")
for n,t in V.items(): show(n,t)
for n,f in bad.items(): show(n,f(s))
