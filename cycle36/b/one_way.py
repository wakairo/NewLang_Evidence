#!/usr/bin/env python3
"""Row T12 of #2687: what a person vouches for on one way only stays in the record after the ways meet. usage: one_way.py NEWLANGC OUTDIR"""
import os, sys
import assurance as A
cc, out = sys.argv[1:3]; cc = os.path.abspath(cc); os.makedirs(out, exist_ok=True); os.chdir(out)
NODE='''struct Page { no: u8, tag: u8 }
struct Keep { at: ptr<Page>, mem: Allocation, life: LifetimeDomain }
'''
END='''fn end(k: Keep) -> u8 {
    let Keep { at, mem, life } = k;
    let page = loan_read(life) { |stable| let here = ref_from_ptr(read, at, stable); read(here) };
    let gone = loan_exclusive_read(life) { |ending| destroy(at, ending) };
    let all = erase_slot<Page>(gone);
    finalize_domain(life);
    deallocate(mem, all);
    page@no
}
'''
PEEK=END+'''fn peek(a: Keep, b: Keep, c: bool, n: u8) -> u8 {
    let Keep { at: pa, mem: ma, life: la } = a;
    let Keep { at: pb, mem: mb, life: lb } = b;
    let p = if (c) { pa } else { pb };
    let x = loan_read(la) { |s| %s };
    let ga = end(Keep { at: pa, mem: ma, life: la });
    let gb = end(Keep { at: pb, mem: mb, life: lb });
    x
}
'''
G='fn g(a: Keep, b: Keep, c: bool, n: u8) -> u8 { let y = peek(a, b, c, n); y / u8(3) }\n'
C={
'assert, one arm':('fn f(a: u8, c: bool) -> u8 { let v = if (c) { assert(a < u8(8)); a } else { u8(1) }; v + u8(100) }','f','+','f/%/assert'),
'assert, loop continue':('fn f(a: u8, n: u8) -> u8 { loop (i = u8(0), v = u8(0)) { if (i < n) { if (i < u8(3)) { assert(a < u8(8)); continue(i + u8(1), a); } else { continue(i + u8(1), v); } } else { break v; } } }\nfn g(a: u8, n: u8) -> u8 { f(a, n) / u8(2) }','g','/','f/%/assert'),
'unchecked, one arm':(NODE+PEEK%('if (c) { let r = unchecked ref_from_ptr(read, p, s); read(r@no) } else { u8(1) }')+G,'g','/','peek/%/unchecked unchecked'),
'unchecked, one arm, own row':(NODE+PEEK%('{ let v = if (c) { let r = unchecked ref_from_ptr(read, p, s); read(r@no) } else { u8(1) }; v / u8(2) }')+G,'peek','/','peek/%/unchecked unchecked'),
'unchecked, loop continue':(NODE+PEEK%('loop (i = u8(0), v = u8(0)) { if (i < n) { if (i < u8(3)) { let r = unchecked ref_from_ptr(read, p, s); continue(i + u8(1), read(r@no)); } else { continue(i + u8(1), v); } } else { break v; } }')+G,'g','/','peek/%/unchecked unchecked'),
'C, one arm':('unchecked extern(c) fn e() -> u8;\nfn f(a: u8, c: bool) -> u8 { let v = if (c) { e() } else { a }; v / u8(3) }\nfn g(a: u8, c: bool) -> u8 { f(a, c) / u8(2) }','g','/','e/%/extern'),
}
open('h','w').write('x')
for n,(t,f,op,p) in C.items():
    open('a.nl','w').write(t+'\n'); R=A.record(cc,'a.nl','check',['h'])
    if not R['accepted']: print('REFUSED',n,R['refused'][:2]); continue
    a,b=p.split('%')
    for r in R['rows']:
        if r['function']==f and r['operation']==op and r['ground']=='static': print('ok ' if any(x.startswith(a) and x.endswith(b) for x in r.get('relies',r['premises'])) else 'MISSING',n,r['id'],[x for x in r.get('relies',r['premises'])])
t,f,op,p=C['unchecked, one arm']; t=t.replace('unchecked ref_from_ptr(read, p, s)','ref_from_ptr(read, pa, s)')+'fn apart(x: u8) -> u8 { x / u8(2) }\n'
for name,x in(('without the unchecked',t),('a function that does not reach it',C['unchecked, one arm'][0]+'fn apart(x: u8) -> u8 { x / u8(2) }\n')):
    open('a.nl','w').write(x); R=A.record(cc,'a.nl','check',['h'])
    if not R['accepted']: print('REFUSED',name,R['refused'][:1]); continue
    w='g' if name[0]=='w' else 'apart'; q=[r for r in R['rows'] if r['function']==w and r['operation']=='/'][0]; print('ok ' if not q.get('relies',q['premises']) else 'TOO MUCH',name,q.get('relies'))
