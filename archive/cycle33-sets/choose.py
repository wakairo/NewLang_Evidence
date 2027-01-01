"""choose.py NEW OLD SEED COUNT [--keep DIR]: functions that hand back one of the owners they received, or nearly so (#2596, `choose`), with the truth by construction.
Two boxes {d: HeapArray<u8>, k: usize}, straight or in a sum `Cab { Sealed(Box), Vacant }`. An arm gives back: a, b, the array of one with the number of the other, one with
another number, one with a new array, or (sum) Vacant. 0 to 3 functions on top pass the arguments on, sometimes swapped. Arms are `if` or `match`. The caller then
reads the element I, or the element number k, of the result. Right: in range for every arm that can be taken. Every accepted right program runs with ASan and UBSan for both c."""
import sys,random,subprocess,tempfile,pathlib,collections
from concurrent.futures import ThreadPoolExecutor
def make(seed):
    r=random.Random(seed); S=r.random()<.5; T='Cab' if S else 'Box'; M=r.random()<.4; depth=r.choice((0,0,1,2,3))
    L=[r.choice((2,5,6,8)) for _ in'ab']; K=[r.randrange(l) for l in L]; V=[S and r.random()<.1 for _ in'ab']
    W=lambda e:f'Cab::Sealed({e})' if S else e
    def arm():
        k=r.choice(('a','b','a','b','a','b','cross','num','new')+(('vac',) if S else ())); i='ab'.index(k) if k in 'ab' and len(k)==1 else r.randrange(2); return k,i,r.choice((0,1,3,5)),r.choice((1,4,6,8))
    def body(a):   # inside: da ka db kb, all open
        k,i,n,l=a; x,y='ab'[i],'ab'[1-i]
        if k in('a','b'): return f'release_heap(d{y}); '+W(f'Box {{ d: d{x}, k: k{x} }}'),lambda q:(q[i][0],q[i][1])
        if k=='cross': return f'release_heap(d{y}); '+W(f'Box {{ d: d{x}, k: k{y} }}'),lambda q:(q[i][0],q[1-i][1])
        if k=='num': return f'release_heap(d{y}); '+W(f'Box {{ d: d{x}, k: usize({n}) }}'),lambda q:(q[i][0],n)
        if k=='vac': return 'release_heap(da); release_heap(db); Cab::Vacant',lambda q:None
        return f'release_heap(d{y}); match try_heap_array<u8>(usize({l})) {{ None => {{ '+W(f'Box {{ d: d{x}, k: k{x} }}')+f' }}, Some(e) => {{ release_heap(d{x}); '+W(f'Box {{ d: e, k: k{x} }}')+' }, }',lambda q:(l,q[i][1])
    A=[arm(),arm()]; B=[body(a) for a in A]
    o=['struct Box { d: HeapArray<u8>, k: usize }','sum Cab { Sealed(Box), Vacant, }','sum Side { Left, Right, }']; P='Side' if M else 'bool'
    sel=(lambda x,y:f'match p {{ Left => {{ {x} }}, Right => {{ {y} }}, }}') if M else (lambda x,y:f'if (p) {{ {x} }} else {{ {y} }}')
    if S:  # a Vacant one: give back the other, as it is
        o.append(f'fn open2(xa: Box, xb: Box, p: {P}) -> Cab {{ let Box {{ d: da, k: ka }} = xa; let Box {{ d: db, k: kb }} = xb; {sel(B[0][0],B[1][0])} }}')
        o.append(f'fn g0(a: Cab, b: Cab, p: {P}) -> Cab {{ match a {{ Vacant => {{ b }}, Sealed(xa) => {{ match b {{ Vacant => {{ Cab::Sealed(xa) }}, Sealed(xb) => {{ open2(xa, xb, p) }}, }} }}, }} }}')
    else: o.append(f'fn g0(a: Box, b: Box, p: {P}) -> Box {{ let Box {{ d: da, k: ka }} = a; let Box {{ d: db, k: kb }} = b; {sel(B[0][0],B[1][0])} }}')
    sw=False
    for j in range(1,depth+1): s=r.random()<.4; sw^=s; o.append(f'fn g{j}(a: {T}, b: {T}, p: {P}) -> {T} {{ g{j-1}({"b, a" if s else "a, b"}, p) }}')
    q=list(zip(L,K)); vv=V
    if sw: q=q[::-1]; vv=V[::-1]
    if vv[0]: out=[None if vv[1] else q[1]]*2
    elif vv[1]: out=[q[0]]*2
    else: out=[b[1](q) for b in B]
    use=r.choice(('I','k')); real=[x for x in out if x]; I=max(0,min([x[0] for x in real] or [3])-1+(r.random()<.35))
    ok=all((I if use=='I' else x[1])<x[0] for x in real); want=[x[1] if x else 99 for x in out]
    rd=f'let y = loan_read(r) {{ |w| read(element(array_span(w@d), {f'usize({I})' if use=="I" else "read(w@k)"})) }}; let Box {{ d: dr, k: kr }} = r; release_heap(dr); if (y == u8(255)) {{ usize(77) }} else {{ kr }}'
    mk=lambda i:f'Cab::Vacant' if V[i] else W(f'Box {{ d: h{i}, k: usize({K[i]}) }}'); pre=''.join(f'release_heap(h{i}); ' for i in(0,1) if V[i])
    call=f'g{depth}({mk(0)}, {mk(1)}, {"if (c) { Side::Left } else { Side::Right }" if M else "c"})'
    end=f'match {call} {{ Vacant => {{ usize(99) }}, Sealed(r) => {{ {rd} }}, }}' if S else f'let r = {call}; {rd}'
    o.append(f'export(c) fn go(c: bool) -> usize {{ match try_heap_array<u8>(usize({L[0]})) {{ None => {{ usize(0) }}, Some(h0) => {{ match try_heap_array<u8>(usize({L[1]})) {{ None => {{ release_heap(h0); usize(0) }}, Some(h1) => {{ {pre}{end} }}, }} }}, }} }}')
    return '\n'.join(o)+'\n',ok,want,tuple(sorted(a[0] for a in A))+(T,)
def one(a):
    N,O,s=a; src,ok,want,kind=make(s); R=[]; run='-'
    with tempfile.TemporaryDirectory() as d:
        f=pathlib.Path(d)/'x.nl'; f.write_text(src)
        for c in(N,O):
            p=subprocess.run([c,'--check',str(f)],capture_output=True,text=True); import re; m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); R.append('ok' if p.returncode==0 else m[1] if m else str(p.returncode))
        e=subprocess.run([N,'--emit-c-library','x',str(f)],cwd=d,capture_output=True).returncode==0
        if e:
            h=(pathlib.Path(d)/'x.h').read_text(); g=re.search(r'(\w*go)\s*\(',h)[1]
            (pathlib.Path(d)/'m.c').write_text(f'#include "x.h"\n#include <stdio.h>\nint main(void){{printf("%d %d",(int){g}(1),(int){g}(0));}}')
            q=subprocess.run('gcc -std=c17 -w -fsanitize=address,undefined -fno-sanitize-recover=all x.c m.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True)
            run='right' if q.returncode==0 and q.stdout==f'{want[0]} {want[1]}' else 'BAD '+q.stdout+q.stderr[:200]
    return s,ok,R,e,run,kind
if __name__=='__main__':
    N,O,S,C=sys.argv[1:5]
    with ThreadPoolExecutor(4) as x: T=list(x.map(one,[(N,O,int(S)*10**6+i) for i in range(int(C))]))
    print('right',sum(t[1] for t in T),'accepted NEW',sum(t[1] and t[2][0]=='ok' for t in T),'OLD',sum(t[1] and t[2][1]=='ok' for t in T),'| wrong',sum(not t[1] for t in T),'ACCEPTED NEW',[t[0] for t in T if not t[1] and(t[2][0]=='ok' or t[3])],'OLD',sum(not t[1] and t[2][1]=='ok' for t in T))
    print('LOST',[t[0] for t in T if t[2]!=[t[2][0]]*2 and t[2][1]=='ok'],'| check and C differ',[t[0] for t in T if (t[2][0]=='ok')!=t[3]],'| run',collections.Counter(t[4] for t in T if t[1]).most_common(4))
    print('right, refused',collections.Counter(t[2][0] for t in T if t[1] and t[2][0]!='ok').most_common(6),'| wrong, refused',collections.Counter(t[2][0] for t in T if not t[1]).most_common(6)); print('by arms, right accepted/right, wrong:',{'+'.join(k):(sum(t[5]==k and t[1] and t[2][0]=='ok' for t in T),sum(t[5]==k and t[1] for t in T),sum(t[5]==k and not t[1] for t in T)) for k in sorted({t[5] for t in T})})
