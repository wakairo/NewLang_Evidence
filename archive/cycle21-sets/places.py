"""places.py COMPILER SEED COUNT [--base OLD]: what stands where a value may stand (#2557, PR 2618), with the truth known by construction.
One number X is compared with len(s), then other things happen, then X is used as an index. X stands in one of these places:
  payload   a field of a struct that a borrowed match lends          deep    a field of a field of it
  owner     a Copy field of a local struct that also owns a HeapArray, a LifetimeDomain
  lent      a local that is lent                                      flag    the comparison itself, kept in a bool that is local, a parameter or a payload
  carried   beside a `unit` that a loop carries                       ender   a loop ends the owner that came in and returns
Between comparison and use: writes to other places, and at most one that breaks what was compared: directly, through a function, as a whole, by a loan,
by replace, inside an `if`. The program is wrong when such a write can happen; `ender` is wrong when the owner is ended twice, never or used later.
Counted: wrong ones accepted (must be 0), right ones refused, by place. Every accepted program becomes C and runs with ASan and UBSan; the number that
it returns must be the one that this file computes."""
import sys,random,subprocess,tempfile,pathlib,collections,re,os
from concurrent.futures import ThreadPoolExecutor
HEAD='''struct Q { z: usize, w: usize }
struct P { x: usize, y: usize, q: Q }
struct O { data: HeapArray<u8>, x: usize, y: usize, q: Q }
struct D { d: LifetimeDomain, x: usize, y: usize, q: Q }
sum S { A(P), B(usize), C, }
sum F { On(bool), Off, }
fn put(r: ref<write,usize>, v: usize) -> unit { store(r, v); }
fn put_q(r: ref<write,Q>, v: usize) -> unit { store(r@z, v); }
fn turn(r: ref<write,bool>, v: bool) -> unit { store(r, v); }
'''
def steps(r,ref,field,wrong):
    """statements on a place of type P (ref: it is a reference), and what they do to the state {x,y,z,w}"""
    # returns text, list of python lambdas
    other=[f for f in('x','y','z','w') if f!=field]; at={'x':ref+'@x','y':ref+'@y','z':'g@z','w':'g@w'}; O=[]
    def w(f,v,val,cond=None):
        k=r.randrange(4); p=at[f] if LOC is None else None
        if LOC is None: t=[f'store({p}, {v});',f'put({p}, {v});',f'let old{len(O)} = replace({p}, {v});',f'store({p}, {v});'][k]
        elif f in 'xy': t=[f'loan_write({LOC}@{f}) {{ |m| store(m, {v}) }};',f'loan_write({LOC}@{f}) {{ |m| put(m, {v}) }};',f'loan_write({LOC}) {{ |m| put(m@{f}, {v}) }};',f'loan_write({LOC}@{f}) {{ |m| let o = replace(m, {v}); unit }};'][k]
        else: t=[f'loan_write({LOC}@q) {{ |m| store(m@{f}, {v}) }};',f'loan_write({LOC}@q) {{ |m| put(m@{f}, {v}) }};',f'loan_write({LOC}) {{ |m| let k = m@q; put(k@{f}, {v}) }};',f'loan_write({LOC}@q) {{ |m| let o = replace(m@{f}, {v}); unit }};'][k]
        if f=='z' and r.random()<.3: t=f'put_q(g, {v});' if LOC is None else f'loan_write({LOC}@q) {{ |m| put_q(m, {v}) }};'
        if cond: t=f'if ({cond[0]}) {{ {t} }} else {{ unit }};'
        O.append((t,f,val,cond[1] if cond else (lambda n,l:True)))
    LOC=ref[1:] if ref[0]=='*' else None
    C=[None,('n > usize(3)',lambda n,l:n>3),('len(s) > usize(2)',lambda n,l:l>2)]
    n=r.randrange(0,4); hit=r.randrange(n+1) if wrong else -1
    for i in range(n+1):
        if i==hit: w(field,'n',lambda n:n,r.choice(C))
        elif i<n:
            c=r.randrange(100); w(r.choice(other),*r.choice([('n',lambda n:n),(f'usize({c})',lambda n,c=c:c)]),r.choice(C))
    return O
def numeric(r,wrong):
    place=r.choice(['payload','deep','owner','domain','lent','carried']); field={'payload':r.choice('xy'),'deep':r.choice('zw'),'lent':'x'}.get(place) or r.choice('xyzw')
    if place in('payload','deep','carried'): ref='p'; get=f'read({"p" if field in "xy" else "g"}@{field})'
    else: ref='*t'; get=f't@{field}' if field in 'xy' else f'loan_read(t@q) {{ |h| read(h@{field}) }}'
    ops=steps(r,ref,field,wrong); body=''.join('        '+t+'\n' for t,*_ in ops); P='P { x: n, y: usize(1), q: Q { z: n, w: usize(2) } }'
    chk=f'if ({get} >= len(s)) {{ BAD }} else {{ unit }};'; use=f'usize(read(element(s, {get})))'
    if place in('payload','deep'):
        t='export(c) fn go(nonnull s: span<read,u8>, n: usize) -> usize {\n    let v = if (n < usize(9)) { S::A('+P+') } else { S::B(n) };\n    loan_write(v) { |m| match m {\n      A(p) => { inner(p, s, n) },\n      B(k) => { usize(500) },\n      C => { usize(600) },\n    } }\n}\n'
        # the statements stand in the arm itself or in a function that is given the payload
        inl=r.random()<.6
        code=f'        let g = p@q;\n        if ({get} < len(s)) {{\n{body}        {use}\n        }} else {{ usize(400) }}'
        if inl: t=t.replace('inner(p, s, n)','\n'+code+'\n      ')
        else: t='fn inner(p: ref<write,P>, s: span<read,u8>, n: usize) -> usize {\n'+code+'\n}\n'+t
    elif place=='carried':
        t='fn f(p: ref<write,P>, s: span<read,u8>, n: usize) -> usize {\n    let g = p@q;\n    loop (i = usize(0), u = unit, sum = usize(0)) {\n        if (i >= usize(2)) { return sum; } else { unit };\n        '+chk.replace('BAD','return usize(400);')+'\n'+body+f'        continue(i + usize(1), unit, sum % usize(1000) + {use});\n    }}\n}}\nexport(c) fn go(nonnull s: span<read,u8>, n: usize) -> usize {{\n    if (n >= usize(9)) {{ return usize(500); }} else {{ unit }};\n    let v = {P};\n    loan_write(v) {{ |p| f(p, s, n) }}\n}}\n'
    else:
        A={'owner':('    match try_heap_array<u8>(usize(3)) { None => { usize(700) }, Some(d) => {\n    let t = O { data: d, x: n, y: usize(1), q: Q { z: n, w: usize(2) } };\n','    let O { data, x, y, q } = t; release_heap(data); a\n    }, }\n'),
           'domain':('    let t = D { d: lifetime_domain(), x: n, y: usize(1), q: Q { z: n, w: usize(2) } };\n','    let D { d, x, y, q } = t; finalize_domain(d); a\n'),'lent':(f'    let t = {P};\n','    a\n')}[place]
        t='export(c) fn go(nonnull s: span<read,u8>, n: usize) -> usize {\n    if (n >= usize(9)) { return usize(500); } else { unit };\n'+A[0]+f'    let a = if ({get} < len(s)) {{\n{body}        {use}\n        }} else {{ usize(400) }};\n'+A[1]+'}\n'
    def value(s,n):
        if n>=9: return 500
        st=dict(x=n,y=1,z=n,w=2)
        def once():
            if st[field]>=len(s): return 400
            for _,f,v,c in ops:
                if c(n,len(s)): st[f]=v(n)
            return s[st[field]] if st[field]<len(s) else None
        if place!='carried': return once()
        tot=0
        for _ in(0,1):
            a=once()
            if a==400: return 400
            if a is None: return None
            tot=tot%1000+a
        return tot
    # a write of n to the compared field is harmless when the field held n and nothing else: then the program is right after all
    bad=any(value(bytes(range(l)),n) is None for l in range(8) for n in range(9)) 
    return place,t,wrong,value
def flag(r,wrong):
    k=r.choice(['local','param','payload','byte']); wr=r.choice(['store({}, n < usize(4))','turn({}, n < usize(4))','store({}, true)']); how=wr.format('m')
    use='usize(read(element(s, n)))'; mid=''
    if k=='local': t=f'    let ok = n < len(s);\n    let no = false;\n    loan_write({"ok" if wrong else "no"}) {{ |m| {how} }};\n    if (ok) {{ {use} }} else {{ usize(400) }}\n'; h=''
    elif k=='param': h=f'fn f(ok: bool, s: span<read,u8>, n: usize) -> usize {{\n    if (ok && n < len(s)) {{\n        loan_write(ok) {{ |m| {how} }};\n        if ({"ok" if wrong else "n < len(s)"}) {{ {"usize(read(element(s, n + usize(1))))" if wrong else use} }} else {{ usize(400) }}\n    }} else {{ usize(400) }}\n}}\n'; t='    if (n >= usize(9)) { return usize(400); } else { unit };\n    f(true, s, n)\n'
    elif k=='byte':
        h=''; t=f'    let b = byte(u8(1));\n    let ok = n < len(s);\n    loan_write(b) {{ |m| store(m, byte(u8(2))) }};\n'+(f'    loan_write(ok) {{ |m| {how} }};\n' if wrong else '')+f'    if (ok) {{ {use} }} else {{ usize(400) }}\n'
    else:
        h=''; t=f'    let v = if (n < len(s)) {{ F::On(true) }} else {{ F::Off }};\n    match v {{\n        On(b) => {{ let ok = n < len(s); loan_write({"ok" if wrong else "b"}) {{ |m| {how} }}; if (ok) {{ {"usize(read(element(s, n + usize(1))))" if wrong and "true" in how else use} }} else {{ usize(400) }} }},\n        Off => {{ usize(400) }},\n    }}\n'
    t=h+'export(c) fn go(nonnull s: span<read,u8>, n: usize) -> usize {\n'+t+'}\n'
    def value(s,n):
        if n>=len(s): return 400
        if k=='param' and 0: pass
        return s[n]
    if k=='payload' and wrong and 'true' not in how: wrong=False; value=lambda s,n:400 if n>=len(s) or n>=4 else s[n]      # the payload is there only when n < len(s)
    return 'flag '+k,t,wrong,value
def ender(r,wrong):
    way=r.choice(['twice','never','later','value']) if wrong else ''; m=r.randrange(1,5); k=r.choice(['heap','domain'])
    end='release_heap(h);' if k=='heap' else 'let v = loan_exclusive_read(d) { |w| destroy(p, w) }; finalize_domain(d); deallocate(a, erase_slot<P>(v));'; own='h' if k=='heap' else 'd, p, a'
    e1,e2=end,end
    if way=='twice': e1=end+' '+(end if k=='heap' else 'finalize_domain(d);')
    if way=='never': e1,e2=('',end) if r.random()<.5 else (end,'')
    after=' continue(i + usize(1));' if way=='later' else (' return len(loan_read(h) { |q| array_span(q) });' if k=='heap' else ' return loan_read(d) { |w| let q = ref_from_ptr(read, p, w); read(q@x) };') if way=='value' else ' return i + usize(10);'
    t=f'fn f({"h: HeapArray<u8>" if k=="heap" else "d: LifetimeDomain, p: ptr<P>, a: Allocation"}, n: usize) -> usize {{\n    loop (i = usize(0)) {{\n        if (i >= usize(20)) {{ {e2} return usize(300); }} else {{ unit }};\n        if (i >= n) {{ {e1}{after} }} else {{ unit }};\n        if (i == usize({m+3})) {{ {end} return usize(77); }} else {{ unit }};\n        continue(i + usize(1));\n    }}\n}}\n'
    t+='export(c) fn go(nonnull s: span<read,u8>, n: usize) -> usize {\n'+('    match try_heap_array<u8>(usize(3)) { None => { usize(700) }, Some(h) => { f(h, n) }, }\n' if k=='heap' else '    match try_allocate_one<P>() { None => { usize(700) }, Some(b) => { let OneBacking { allocation, raw } = b; let e = into_slot<P>(raw); let d = lifetime_domain(); let p = loan_read(d) { |w| initialize(e, P { x: n, y: n, q: Q { z: n, w: n } }, w) }; f(d, p, allocation, n) }, }\n')+'}\n'
    def value(s,n): return n+10 if n<=m+3 else 77
    return 'ender '+k,t,wrong,value
def make(seed):
    r=random.Random(seed); wrong=r.random()<.45; k=r.random(); place,t,wrong,value=(numeric if k<.7 else flag if k<.88 else ender)(r,wrong)
    if place in('payload','deep','owner','domain','lent','carried') and wrong:
        # n is written where n was: harmless unless the field began as something else; make the written value larger
        t=re.sub(r'((?:store|put|put_q|replace)\([^;]*?), n\)',r'\1, big)',t)
        t=re.sub(r'(?m)^((?:export\(c\) )?fn (?:go|inner|f)\([^\n]*\{\n)(?=(?:(?!^\}).*\n)*?.*\bbig\b)',r'\1    let big = if (n < usize(9)) { n + n + usize(3) } else { usize(7) };\n',t)
    return place,HEAD+t,wrong,value
IN=[(l,n) for l in range(0,8) for n in(0,1,2,3,4,5,6,7,8,9,1000)]
MAIN='#include <stdio.h>\n#include <stdlib.h>\n#include "lib.h"\nint main(void){static const unsigned v[][2]={'+','.join(f'{{{a},{b}}}' for a,b in IN)+'};for(unsigned i=0;i<sizeof v/sizeof*v;i++){unsigned char*p=malloc(v[i][0]?v[i][0]:1);if(v[i][0]==0){free(p);p=malloc(1);}for(unsigned k=0;k<v[i][0];k++)p[k]=(unsigned char)(k*7+1);printf("%zu\\n",go(p,v[i][0],v[i][1]));free(p);}}\n'
def one(a):
    c,b,seed=a; place,t,wrong,value=make(seed)
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d)/'a.nl').write_text(t); q=subprocess.run([c,'--emit-c-library','lib','a.nl'],cwd=d,capture_output=True,text=True); code=(re.search(r'error\(\w+\)\[([A-Z0-9-]+)\]',q.stderr) or [0,'?'])[1] if q.returncode else 'ok'
        old=subprocess.run([b,'--check','a.nl'],cwd=d,capture_output=True).returncode==0 if b else None; run=''
        if code=='ok' and not wrong:
            (pathlib.Path(d)/'m.c').write_text(MAIN); g=subprocess.run(['gcc','-std=c17','-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all','lib.c','m.c','-o','m'],cwd=d,capture_output=True,text=True)
            if g.returncode: run='gcc '+g.stderr[:300]
            else:
                x=subprocess.run(['./m'],cwd=d,capture_output=True,text=True); want=[value(bytes(k*7+1 for k in range(l)),n) for l,n in IN]
                if x.returncode: run='run '+x.stderr[:300]
                elif x.stdout.split()!=[str(w) for w in want]: run='value '+str([(i,w,g) for i,w,g in zip(IN,want,x.stdout.split()) if str(w)!=g][:3])
    return seed,place,wrong,code,old,run,t
def main():
    c,seed,n=sys.argv[1:4]; b=sys.argv[5] if len(sys.argv)>5 else None; seed=int(seed); T=collections.OrderedDict(); bad=[]
    with ThreadPoolExecutor(4) as x: R=list(x.map(one,[(c,b,seed*1000003+i) for i in range(int(n))]))
    print('place | right: accepted, by OLD | wrong: refused | codes of right ones refused')
    for p in sorted({r[1] for r in R}):
        G=[r for r in R if r[1]==p and not r[2]]; W=[r for r in R if r[1]==p and r[2]]
        print(f'{p:13} {sum(r[3]=="ok" for r in G)}/{len(G)}, {sum(bool(r[4]) for r in G)} | {sum(r[3]!="ok" for r in W)}/{len(W)} | {dict(collections.Counter(r[3] for r in G if r[3]!="ok"))}  wrong: {dict(collections.Counter(r[3] for r in W).most_common(4))}')
    F=[r for r in R if r[2] and r[3]=='ok']; X=[r for r in R if r[5]]; L=[r for r in R if r[4] and r[3]!='ok']
    print('WRONG ACCEPTED',len(F),'| C WRONG',len(X),'| LOST',len(L))
    for r in(F[:2]+X[:2]+L[:2]): print(r[0],r[1],r[3],r[5],'\n'+r[6][len(HEAD):])
    if '-v' in sys.argv:
        for p in sorted({r[1] for r in R}):
            r=next((r for r in R if r[1]==p and not r[2] and r[3]!='ok'),None)
            if r: print(p,r[3],'\n'+r[6][len(HEAD):])
if __name__=='__main__': main()
