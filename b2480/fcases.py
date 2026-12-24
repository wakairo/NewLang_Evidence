"""F's counterexamples (#2480 issuecomment-8022989476): before and after each rule, in real C."""
from mini import *; from run import *; import samples as S, vlist
N='struct N { v: u32, w: u32, next: link<N> }\n'
def two(b,A='D',B='D'): return N+LIBF+f'''fn main() -> () {{ domain D; domain E; alloc N as g {{ let a = init(g, {A}, 1, 5, none<N>@{A}); alloc N as h {{ let b = init(h, {B}, 2, 6, none<N>@{B});
 {b} }} else {{}} }} else {{}} finalize D; finalize E; }}'''
LIBF='fn end(D: domain, p: ptr<N>@D) -> (u32) { take p as (v, w, n), g { free g; return 1; } else { return 0; } }\n'
C={ # name: (the missing rule, source)
 '1 copied pointer kept over a call':('effect',two('let y = b; let ok = end(D, b); out y.v;')),
 '2 link into another set':('dom',two('a.next = some(b); let q = a.next; a.next = none<N>@D; let ok = end(E, b); match q { none {} some(p) { out p.v; } }','D','E')),
 '3 field pointer told apart by address':('field',two('let q = field(b.w); if same(q, b) {} else { take b as (v, w, n), k { free k; out load(q); } else {} }')),
 '4 sets exchanged round a loop':('ident',two('''let (s, t) = loop (s = D, t = E, i = 1) { if i == 0 { break s, t; } else { continue t, s, i - 1; } }
    a.next = none<N>@D; alloc N as k { let c = init(k, s, 3, 7, some(b)); let q = c.next; c.next = none<N>@D; let ok = end(t, b2); match q { none {} some(p) { out p.v; } } } else {}''').replace('b2','b')),
 'misreading 1: fact born at match':('birth',two('a.next = some(b); let q = a.next; a.next = none<N>@D; take b as (v, w, n), k { free k; } else {} match q { none {} some(p) { out p.v; } }')),
 'loop entry invents distinctness':('carry_dis',two('let r = loop (x = some(b), y = some(b)) { match x { none { break 0; } some(p) { match y { none { break 0; } some(q) { take p as (v, w, n), k { free k; out q.v; break 1; } else { break 0; } } } } } } out r;')),
}
# case 4 needs its own ending: after one exchange s is E and t is D
C['4 sets exchanged round a loop']=('ident',N+LIBF+'''fn main() -> () { domain D; domain E; alloc N as h { let b = init(h, D, 2, 6, none<N>@D);
  let (s, t) = loop (s = D, t = E, i = 1) { if i == 0 { break s, t; } else { continue t, s, i - 1; } }
  // the checker still believes s is D; it is E. The new node goes into E and links to b in D.
  alloc N as k { let c = init(k, s, 3, 7, some(b)); let o1 = end(s, c); } else {} let o2 = end(s, b); finalize s; finalize t; } else { finalize D; finalize E; } }''')
C['a parameter lost on one exit only']=('keep',two('let ok = end(D, b); out b.v;'))
C['7 pointer the loop never names']=('cap',two('''a.next = some(b); let y = b;
  loop (i = 0) { match a.next { none { break; } some(q) { a.next = none<N>@D; let ok = end(D, q); if ok == 1 { break; } else { break; } } } } out y.v;'''))
C['6 stale false result']=('birth',two('''a.next = some(b); let x = b; let ok = end(D, x); match a.next { none {} some(w) { a.next = none<N>@D; let o2 = end(D, w); if ok == 0 { out x.v; } else {} } }'''))
print('rule removed -> accepted, then run under ASan | rule present')
for k,(bug,src) in C.items():
    c=Checker(parse(src),[bug])
    try: c.check(); a='ACCEPTED'
    except Reject as e: a='rejected '+str(e)
    r=''
    if a=='ACCEPTED':
        rc,out,err=native(c,[([],0)],('-O1','-fsanitize=address,undefined'),'gcc-14')[0]
        r=next((l for l in err.splitlines() if 'ERROR' in l),err.strip()[:80])[:75]; r=r.split('on address')[0]
        try: Run(c.prog).main(); m='model: no UB'
        except UB as e: m='model UB: '+str(e)
        except Trap: m='model trap'
        r+=f' rc={rc} out={out} | {m}'
    print(f'{k}\n   without: {a} {r}\n   with:    {check(src)}')
# 5 must work: release the head of a singly linked list while it still points on
src=N+'''fn main() -> () { domain D; alloc N as g { let n = init(g, D, 1, 5, none<N>@D); alloc N as h { let x = init(h, D, 2, 6, some(n));
  take x as (v, w, nx), k { free k; match nx { none {} some(m) { take m as (v, w, z), k { free k; out 1; } else { out 0; } } } } else { out 9; } } else {} } else {} finalize D; }'''
c=Checker(parse(src)); c.check()
for fl in ((),('-DNO_UNREF',)): print('5 head released with x.next = n',fl or 'with the rule',native(c,[([],0)],('-O1',)+fl,'gcc-14')[0])
# F's precision question: `next` saved before calling the removing function
src=vlist.f('let (s2, h2, t2, nx, ok) = list_remove(s, h, t, p);\n        if ok == 1 { continue s2, h2, t2, nx, n + 1; } else { break s2, h2, t2, n; }',
 '''let nx = p.next; if same(nx, some(p)) { break s, h, t, n; } else {
        let (s2, h2, t2, nn, ok) = list_remove(s, h, t, p);
        if ok == 1 { continue s2, h2, t2, nx, n + 1; } else { break s2, h2, t2, n; } }''')
print('next saved before remove(), compared with same():',check(src))
print('broken checkers on the hand-written faults: newly accepted')
for b in ['kill','back','store','dom','alias','effect','take_self','carry_dis','field','ident','birth','keep','cap']:
    print('  ',b,[k for k,(x,_) in S.bad.items() if check(x,[b])[0]]+[k for k,(_,x) in C.items() if not check(x)[0] and check(x,[b])[0]])
