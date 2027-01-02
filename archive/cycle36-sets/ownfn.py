#!/usr/bin/env python3
"""ownfn.py HIDDEN NORMAL [OLD...] [--via] -- functions that only give back or end the owners they receive (word A of #2596, work ahead of cycle 36).
The two owners are made in the entry itself, so for the version without bodies (HIDDEN) the word of the one function decides. What lives after the call, under which names and with
which numbers, is known here from the function; each act of the caller is right or wrong by that alone. Accepted right ones run under ASan, and the value is compared."""
import collections,os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
H='''struct N { k: u8, next: Option<ptr<N>> }
struct O { r: ptr<N>, a: Allocation, d: LifetimeDomain }
'''
T2='struct Two { pr: ptr<N>, pa: Allocation, pd: LifetimeDomain, qr: ptr<N>, qa: Allocation, qd: LifetimeDomain }\n'; TK='struct OK { r: ptr<N>, a: Allocation, d: LifetimeDomain, k: u8 }\n'; TR='struct OR { r: ptr<N>, a: Allocation, d: LifetimeDomain, p: ptr<N> }\n'
OP=lambda h,i:f'let O {{ r: r{i}, a: a{i}, d: d{i} }} = {h}; '
RE=lambda i,j=None,l=None:f'O {{ r: r{i}, a: a{j or i}, d: d{l or i} }}'
END=lambda i:f'let e{i} = loan_exclusive_read(d{i}) {{ |w| destroy(r{i}, w) }}; deallocate(a{i}, erase_slot<N>(e{i})); finalize_domain(d{i}); '
NEW=lambda n,i,v,no,body:f'match try_allocate_one<N>() {{ None => {{ {no} }}, Some(g{i}) => {{ let OneBacking {{ allocation, raw }} = g{i}; let a{i} = allocation; let s{i} = into_slot<N>(raw); let d{i} = lifetime_domain(); let r{i} = loan_read(d{i}) {{ |s| initialize(s{i}, N {{ k: u8({v}), next: Option<ptr<N>>::None }}, s) }}; {body} }}, }}'
GET=lambda r,d:f'loan_read({d}) {{ |t| let w = ref_from_ptr(read, {r}, t); read(w@k) }}'
PUT=lambda r,d,v:f'loan_read({d}) {{ |t| let w = ref_from_ptr(write, {r}, t); store(w@k, {v}) }}; '
CL='fn close(o: O) -> unit { '+OP('o',1)+END(1)+'unit }\n'
M2=lambda p,q,pa=None,qa=None,pd=None,qd=None:f'Two {{ pr: r{p}, pa: a{pa or p}, pd: d{pd or p}, qr: r{q}, qa: a{qa or q}, qd: d{qd or q} }}'
U2=lambda c,u,v,n:f'let Two {{ pr: r{n}1, pa: a{n}1, pd: d{n}1, qr: r{n}2, qa: a{n}2, qd: d{n}2 }} = {c}; let {u} = O {{ r: r{n}1, a: a{n}1, d: d{n}1 }}; let {v} = O {{ r: r{n}2, a: a{n}2, d: d{n}2 }}; '
# name: (functions, call: x and y are O, gives names; what lives: {who: (name of the O, its number, or None if not known)}, allocations crossed)
F={
'ends the first':(CL,'close(x); ',{'y':('y',2)}),
'ends the second':(CL,'close(y); ',{'x':('x',1)}),
'gives it back':('fn same(o: O) -> O { o }\n','let z = same(x); ',{'x':('z',1),'y':('y',2)}),
'makes it again':('fn same(o: O) -> O { '+OP('o',1)+RE(1)+' }\n','let z = same(x); ',{'x':('z',1),'y':('y',2)}),
'twice':('fn same(o: O) -> O { '+OP('o',1)+RE(1)+' }\n','let z = same(x); let z2 = same(z); let y2 = same(y); ',{'x':('z2',1),'y':('y2',2)}),
'gives back two':(T2+'fn both(a: O, b: O) -> Two { '+OP('a',1)+OP('b',2)+M2(1,2)+' }\n',U2('both(x, y)','u','v',5),{'x':('u',1),'y':('v',2)}),
'turns them round':(T2+'fn both(a: O, b: O) -> Two { '+OP('a',1)+OP('b',2)+M2(2,1)+' }\n',U2('both(x, y)','u','v',5),{'x':('v',1),'y':('u',2)}),
'turns them round twice':(T2+'fn both(a: O, b: O) -> Two { '+OP('a',1)+OP('b',2)+M2(2,1)+' }\n',U2('both(x, y)','u','v',5)+U2('both(u, v)','u2','v2',6),{'x':('u2',1),'y':('v2',2)}),
'arguments turned round':(T2+'fn both(a: O, b: O) -> Two { '+OP('a',1)+OP('b',2)+M2(1,2)+' }\n',U2('both(y, x)','u','v',5),{'x':('v',1),'y':('u',2)}),
'keeps the first':('fn one(a: O, b: O) -> O { '+OP('b',1)+END(1)+'a }\n','let z = one(x, y); ',{'x':('z',1)}),
'keeps the second':('fn one(a: O, b: O) -> O { '+OP('a',1)+END(1)+'b }\n','let z = one(x, y); ',{'y':('z',2)}),
'keeps the second, through another':(CL+'fn one(a: O, b: O) -> O { close(a); b }\n','let z = one(x, y); ',{'y':('z',2)}),
'ends both':('fn all(a: O, b: O) -> unit { '+OP('a',1)+OP('b',2)+END(2)+END(1)+'unit }\n','all(x, y); ',{}),
'writes, gives back':('fn put(o: O, v: u8) -> O { '+OP('o',1)+PUT('r1','d1','v')+RE(1)+' }\n','let z = put(x, u8(6)); ',{'x':('z',6),'y':('y',2)}),
'reads, ends':('fn last(o: O) -> u8 { '+OP('o',1)+'let k = '+GET('r1','d1')+'; '+END(1)+'k }\n','let k9 = last(x); ',{'y':('y',2)}),
'gives back with the number':(TK+'fn with(o: O) -> OK { '+OP('o',1)+'let k = '+GET('r1','d1')+'; OK { r: r1, a: a1, d: d1, k: k } }\n','let OK { r: r5, a: a5, d: d5, k: k9 } = with(x); let z = O { r: r5, a: a5, d: d5 }; ',{'x':('z',1),'y':('y',2)}),
'gives back with its ptr':(TR+'fn with(o: O) -> OR { '+OP('o',1)+'let p = r1; OR { r: r1, a: a1, d: d1, p: p } }\n','let OR { r: r5, a: a5, d: d5, p: rx0 } = with(x); let z = O { r: r5, a: a5, d: d5 }; ',{'x':('z',1),'y':('y',2)}),
'either way the same':('fn way(o: O, c: bool) -> O { if (c) { '+OP('o',1)+RE(1)+' } else { o } }\n','let z = way(x, c); ',{'x':('z',1),'y':('y',2)}),
'either way one is ended':('fn way(a: O, b: O, c: bool) -> O { if (c) { '+OP('b',1)+END(1)+'a } else { '+OP('b',2)+END(2)+'a } }\n','let z = way(x, y, c); ',{'x':('z',1)}),
'parts apart':('fn fin(r: ptr<N>, a: Allocation, d: LifetimeDomain) -> unit { let e = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }\n',OP('x',4)+'fin(r4, a4, d4); ',{'y':('y',2)}),
'the allocation alone goes through':('fn keep(a: Allocation) -> Allocation { a }\n',OP('x',4)+'let a5 = keep(a4); let z = O { r: r4, a: a5, d: d4 }; ',{'x':('z',1),'y':('y',2)}),
'the Domain alone goes through':('fn keep(d: LifetimeDomain) -> LifetimeDomain { d }\n',OP('x',4)+'let d5 = keep(d4); let z = O { r: r4, a: a4, d: d5 }; ',{'x':('z',1),'y':('y',2)}),
'the two allocations are turned round':(T2+'fn cross(a: O, b: O) -> Two { '+OP('a',1)+OP('b',2)+M2(1,2,2,1)+' }\n',U2('cross(x, y)','u','v',5),{'x':('u',1),'y':('v',2)},'crossed'),
'turned round, and back':(T2+'fn cross(a: O, b: O) -> Two { '+OP('a',1)+OP('b',2)+M2(1,2,2,1)+' }\n',U2('cross(x, y)','u','v',5)+U2('cross(u, v)','u2','v2',6),{'x':('u2',1),'y':('v2',2)}),
# the word must not say `the same` here: an old ptr is wrong (stale), or the number depends on c
'a new root in the same place':('fn anew(o: O) -> O { '+OP('o',1)+'let e = loan_exclusive_read(d1) { |w| destroy(r1, w) }; let p = loan_read(d1) { |s| initialize(e, N { k: u8(7), next: Option<ptr<N>>::None }, s) }; O { r: p, a: a1, d: d1 } }\n','let z = anew(x); ',{'x':('z',7),'y':('y',2)},'stale x'),
'a new root under a new Domain':('fn anew(o: O) -> O { '+OP('o',1)+'let e = loan_exclusive_read(d1) { |w| destroy(r1, w) }; finalize_domain(d1); let n = lifetime_domain(); let p = loan_read(n) { |s| initialize(e, N { k: u8(7), next: Option<ptr<N>>::None }, s) }; O { r: p, a: a1, d: n } }\n','let z = anew(x); ',{'x':('z',7),'y':('y',2)},'stale x'),
'a new root one way only':('fn anew(o: O, c: bool) -> O { if (c) { '+OP('o',1)+'let e = loan_exclusive_read(d1) { |w| destroy(r1, w) }; let p = loan_read(d1) { |s| initialize(e, N { k: u8(7), next: Option<ptr<N>>::None }, s) }; O { r: p, a: a1, d: d1 } } else { o } }\n','let z = anew(x, c); ',{'x':('z',(0,7)),'y':('y',2)},'stale x'),
'one or the other':('fn way(a: O, b: O, c: bool) -> O { if (c) { '+OP('b',1)+END(1)+'a } else { '+OP('a',2)+END(2)+'b } }\n','let z = way(x, y, c); ',{'x':('z',(2,0))},'stale x'),
'another number each way':('fn num(o: O, c: bool) -> O { '+OP('o',1)+'if (c) { '+PUT('r1','d1','u8(3)').rstrip('; ')+' } else { '+PUT('r1','d1','u8(5)').rstrip('; ')+' }; '+RE(1)+' }\n','let z = num(x, c); ',{'x':('z',(5,3)),'y':('y',2)}),
'the two Domains are turned round':(T2+'fn cross(a: O, b: O) -> Two { '+OP('a',1)+OP('b',2)+M2(1,2,None,None,2,1)+' }\n',U2('cross(x, y)','u','v',5),{'x':('u',1),'y':('v',2)},'domains'),
}
def programs():
    for n,(f,call,live,*cross) in F.items():
        cross=cross[0] if cross else ''
        for first in('call only','write before','read before'):
            kx,ky=(8,2) if first=='write before' else (1,2)
            pre='let rx0 = r1; let ry0 = r2; ' if 'rx0' not in call else 'let ry0 = r2; '
            pre+=PUT('r1','d1','u8(8)') if first=='write before' else f'let b0 = {GET("r1","d1")}; ' if first=='read before' else ''
            pre+=f'let x = {RE(1)}; let y = {RE(2)}; '
            num={w:tuple((kx if w=='x' and not u else u) for u in v) if isinstance(v,tuple) else kx if v==1 and w=='x' else v for w,(z,v) in live.items()}; stale=cross[6:] if cross.startswith('stale') else ''; top=lambda v:max(v) if isinstance(v,tuple) else v; ix={w:11 if w=='x' else 12 for w in live}
            opn=''.join(OP(live[w][0],ix[w]) for w in live); d=lambda w:f'd{ix[w]}'; own=dict(d)if 0 else {w:d(w) for w in live}
            al={w:f'a{ix[w]}' for w in live}
            if cross=='crossed': al={'x':'a12','y':'a11'}
            if cross=='domains': own={'x':'d12','y':'d11'}
            fin=lambda w,a=None,dm=None:f'let e{ix[w]} = loan_exclusive_read({dm or own[w]}) {{ |w| destroy(r{ix[w]}, w) }}; deallocate({a or al[w]}, erase_slot<N>(e{ix[w]})); '
            over=lambda ws:''.join(f'finalize_domain({own[w]}); ' for w in ws)
            done=''.join(fin(w) for w in live)+over(live)
            base=pre+call+opn; R=[]   # (act, right, body after base, value)
            R.append(('ends',1,done+'u8(0)',0))
            for w in live:
                i=ix[w]; v=num[w]; old=f'r{w}0'
                R+=[('reads '+w,1,f'let k = {GET(f"r{i}",own[w])}; '+done+'k',v),
                    ('writes, reads '+w,1,PUT(f'r{i}',own[w],'u8(9)')+f'let k = {GET(f"r{i}",own[w])}; '+done+'k',9),
                    ('looks up '+w,1,f'let t_ = Array<u8,{top(v)+1}>{{{", ".join(["u8(7)"]*(top(v)+1))}}}; let k_ = {GET(f"r{i}",own[w])}; let k = loan_read(t_) {{ |q| read(element(array_span(q), usize(k_))) }}; '+done+'k',7),
                    ('WRONG looks up too far '+w,0,f'let t_ = Array<u8,{top(v)}>{{{", ".join(["u8(7)"]*top(v))}}}; let k_ = {GET(f"r{i}",own[w])}; let k = loan_read(t_) {{ |q| read(element(array_span(q), usize(k_))) }}; '+done+'k',7),
                    ('old ptr of '+w,1,f'let k = {GET(old,own[w])}; '+done+'k',v),
                    ('writes through the old ptr of '+w,1,PUT(old,own[w],'u8(4)')+f'let k = {GET(f"r{i}",own[w])}; '+done+'k',4),
                    ('WRONG forgets the Domain of '+w,0,''.join(fin(u) for u in live)+over([u for u in live if u!=w])+'u8(0)',0),
                    ('WRONG forgets the allocation of '+w,0,done.replace(f'deallocate({al[w]}, erase_slot<N>(e{i})); ','')+'u8(0)',0),
                    ('WRONG ends twice '+w,0,''.join(fin(u) for u in live)+f'let e99 = loan_exclusive_read({own[w]}) {{ |w| destroy(r{i}, w) }}; '+over(live)+'u8(0)',0),
                    ('WRONG reads after the end '+w,0,''.join(fin(u) for u in live)+f'let k = {GET(old,own[w])}; '+over(live)+'k',0),
                    ('WRONG never destroyed '+w,0,''.join(fin(u) for u in live if u!=w)+over(live)+'u8(0)',0)]
            if len(live)==2:
                R+=[('ptr of both',1,f'let k = {GET("rx0",own["x"])}; let m = {GET("ry0",own["y"])}; '+done+'{ k * u8(10) } + m',tuple(u*10+num['y'] for u in num['x']) if isinstance(num['x'],tuple) else num['x']*10+num['y']),
                    ('WRONG x under the Domain of y',0,f'let k = {GET("rx0",own["y"])}; '+done+'k',0),('WRONG y under the Domain of x',0,f'let k = {GET("r12",own["x"])}; '+done+'k',0),
                    ('WRONG allocations exchanged',0,fin('x',al['y'])+fin('y',al['x'])+over(live)+'u8(0)',0),('WRONG Domains exchanged',0,fin('x',None,own['y'])+fin('y',None,own['x'])+over(live)+'u8(0)',0)]
            if stale: R=[('WRONG '+a if 'old ptr' in a and a.endswith(stale) else a,0 if 'old ptr' in a and a.endswith(stale) else ok,b,v) for a,ok,b,v in R if a!='ptr of both']
            for w in {'x','y'}-set(live):
                if live: l=[*live][0]; R+=[(f'WRONG the ptr of {w}, which is ended',0,f'let k = {GET(f"r{w}0",own[l])}; '+done+'k',0),(f'WRONG writes to {w}, which is ended',0,PUT(f'r{w}0',own[l],'u8(1)')+done+'u8(0)',0)]
                R.append((f'WRONG ends {w} again',0,OP(w,21)+END(21)+done+'u8(0)',0))
            for act,ok,b,v in R:
                body=NEW('x',1,1,'u8(99)',NEW('y',2,2,f'{END(1)}u8(98)',base+b))
                yield (n,first,act),ok,H+f+'export(c) fn go(c: bool) -> u8 { '+body+' }\n',v
MAIN='''#include <stdio.h>
#include <stdlib.h>
#include "l.h"
static int at,k; void *__real_malloc(size_t); void *__wrap_malloc(size_t s){return ++k==at?0:__real_malloc(s);} void *__real_calloc(size_t,size_t); void *__wrap_calloc(size_t a,size_t b){return ++k==at?0:__real_calloc(a,b);}
int main(void){for(at=0;at<3;at++)for(int c=0;c<2;c++){k=0;printf("%d ",go(c));}return 0;}
'''
def sh(*c,d=None): return subprocess.run(list(map(str,c)),cwd=d,capture_output=True,text=True,timeout=120)
def one(x):
    name,ok,t,v=x; A=[]; run=''
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t)
        for c in C:
            q=sh(c,'--check','a.nl',d=d); A.append('accepted' if q.returncode==0 else (re.search(r'\[([A-Z0-9-]+)\]',q.stderr) or [0,'?'+q.stderr[:80]])[1])
        if ok and A[1]=='accepted':
            q=sh(C[1],'--emit-c-library','l','a.nl',d=d)
            if q.returncode: run='no C'
            else:
                open(d+'/m.c','w').write(MAIN); q=sh('sh','-c','gcc -std=gnu17 -O1 -g -w -fsanitize=address,undefined -fno-sanitize-recover=all -Wl,--wrap=malloc,--wrap=calloc m.c l*.c -o m && ./m',d=d); g=q.stdout.split()
                run='ran' if q.returncode==0 and g==[str(u) for u in (v if isinstance(v,tuple) else (v,v))]+['99','99','98','98'] else f'DIFFERS {v} {g} {q.stderr[:150]}'
    return name,A,ok,run,t
if __name__=='__main__':
    C=[os.path.abspath(c) for c in sys.argv[1:] if c[0]!='-']; X=list(ThreadPoolExecutor(4).map(one,programs())); print('programs',len(X),'right',sum(x[2] for x in X))
    for i,c in enumerate(C): print(os.path.basename(c),'right',dict(collections.Counter(x[1][i] for x in X if x[2])),'\n   wrong',dict(collections.Counter(x[1][i] for x in X if not x[2])))
    print('run',dict(collections.Counter(x[3] for x in X if x[3]).most_common(6)))
    Z=[x for x in X if x[2] and x[1][0]!='accepted']; print('right, refused without bodies, by function',dict(collections.Counter((x[0][0],x[1][0],x[1][1]) for x in Z)),'\n   by act',dict(collections.Counter(x[0][2] for x in Z).most_common(8)))
    Z=[x for x in X if (x[1][0]=='accepted')>(x[1][1]=='accepted')]; print('only the one without bodies accepts',len(Z),[x[0] for x in Z[:4]])
    for x in X:
        if not x[2] and 'accepted' in x[1]: print('WRONG ACCEPTED',x[0],x[1]); os.environ.get('SHOW') and open(os.environ['SHOW'],'w').write(x[4])
    if os.environ.get('SHOW') and '-r' in sys.argv: open(os.environ['SHOW'],'w').write(next(x[4] for x in X if x[2] and x[1][1]!='accepted'))
