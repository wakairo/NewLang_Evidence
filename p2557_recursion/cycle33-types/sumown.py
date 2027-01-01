"""sumown.py NEWLANGC SEED N [JOBS]: random programs that carry owners inside sums (#2662). Every other program has one fault: an owner is left, is used
twice, or ends with the storage or the Domain of another. FALSE = a fault is accepted. WRONG = the C of an accepted program stops or leaks under ASan and UBSan."""
import random,subprocess,sys,tempfile,collections,re,os,shutil
from concurrent.futures import ThreadPoolExecutor
ONE='match try_allocate_one<u16>() {{ None => {{ {none} }}, Some(g{i}) => {{ let OneBacking {{ allocation: a{i}, raw: r{i} }} = g{i}; {body} }}, }}'
K={ # name: (type, declaration, allocates, value made from i, how x ends)
'domain':('LifetimeDomain','',0,lambda i:('lifetime_domain()',''),lambda x,n:f'finalize_domain({x});'),
'dnum':('K','struct K { life: LifetimeDomain, n: u8 }\n',0,lambda i:('K { life: lifetime_domain(), n: u8(1) }',''),lambda x,n:f'let K {{ life: l{n}, n: y{n} }} = {x}; finalize_domain(l{n});'),
'twodom':('K','struct K { life: LifetimeDomain, more: LifetimeDomain }\n',0,lambda i:('K { life: lifetime_domain(), more: lifetime_domain() }',''),lambda x,n:f'let K {{ life: l{n}, more: y{n} }} = {x}; finalize_domain(y{n}); finalize_domain(l{n});'),
'grant':('G','struct G { alloc: Allocation, raw: Storage }\n',1,lambda i:(f'G {{ alloc: a{i}, raw: r{i} }}',''),lambda x,n:f'let G {{ alloc: l{n}, raw: y{n} }} = {x}; deallocate(l{n}, y{n});'),
'grantdom':('G','struct G { alloc: Allocation, raw: Storage, life: LifetimeDomain }\n',1,lambda i:(f'G {{ alloc: a{i}, raw: r{i}, life: lifetime_domain() }}',''),lambda x,n:f'let G {{ alloc: l{n}, raw: y{n}, life: f{n} }} = {x}; finalize_domain(f{n}); deallocate(l{n}, y{n});'),
'onebacking':('OneBacking','',1,lambda i:(f'OneBacking {{ allocation: a{i}, raw: r{i} }}',''),lambda x,n:f'let OneBacking {{ allocation: l{n}, raw: y{n} }} = {x}; deallocate(l{n}, y{n});'),
'shared':('P','struct P { at: ptr<u16>, alloc: Allocation }\n',1,lambda i:(f'P {{ at: p{i}, alloc: a{i} }}',f'let t{i} = into_slot<u16>(r{i}); let p{i} = loan_read(dom) {{ |s| initialize(t{i}, u16(7), s) }};'),
  lambda x,n:f'let P {{ at: l{n}, alloc: y{n} }} = {x}; let w{n} = loan_exclusive_read(dom) {{ |z| destroy(l{n}, z) }}; let b{n} = erase_slot<u16>(w{n}); deallocate(y{n}, b{n});'),
'owner':('O','struct O { at: ptr<u16>, alloc: Allocation, life: LifetimeDomain }\n',1,lambda i:(f'O {{ at: p{i}, alloc: a{i}, life: d{i} }}',f'let t{i} = into_slot<u16>(r{i}); let d{i} = lifetime_domain(); let p{i} = loan_read(d{i}) {{ |s| initialize(t{i}, u16(7), s) }};'),
  lambda x,n:f'let O {{ at: l{n}, alloc: y{n}, life: f{n} }} = {x}; let w{n} = loan_exclusive_read(f{n}) {{ |z| destroy(l{n}, z) }}; let b{n} = erase_slot<u16>(w{n}); finalize_domain(f{n}); deallocate(y{n}, b{n});'),
}
class G:
    def __init__(g,seed,kinds):
        g.r=random.Random(seed); g.kind=g.r.choice(kinds); g.n=0; g.left=g.r.randint(3,8); g.owners=0
        g.fault=g.r.choice([None,None,None,'leave','twice','swap','skiparm','early']) ; g.done=False; g.sh=g.kind=='shared'
        g.T,g.D,g.al,g.mk,g.end=K[g.kind]; g.fns=not g.sh
    def nm(g,p): g.n+=1; return f'{p}{g.n}'
    def hit(g,f,p=.4):
        if g.fault==f and not g.done and g.r.random()<p: g.done=True; return True
    def fin(g,x):
        return '' if g.hit('leave') else g.end(x,g.nm('e')[1:])+(g.end(x,g.nm('e')[1:]) if g.hit('twice') else '')
    def eat(g,s):
        if g.hit('leave'): return ''
        more=f'eat({s});' if g.fns and g.hit('twice') else ''
        if g.fns and g.r.random()<.5: return f'eat({s});'+more
        q=g.nm('q'); z=g.nm('z'); return f'match {s} {{ Nil => {{ unit }}, Num({z}) => {{ unit }}, Full({q}) => {{ '+('unit' if g.hit('skiparm') else g.fin(q)+' unit')+' }, };'+more
    def rel(g,E): 
        o=''.join(g.end(x,g.nm('e')[1:]) if t=='o' else f'match {x} {{ Nil => {{ unit }}, Num({g.nm("z")}) => {{ unit }}, Full({(q:=g.nm("q"))}) => {{ {g.end(q,g.nm("e")[1:])} unit }}, }};' for x,t in E)
        return o+('finalize_domain(dom);' if g.sh else '')+' unit'
    def go(g,E):
        R=g.r; g.left-=1; os_=[x for x,t in E if t=='o']; ss=[x for x,t in E if t=='s']; c=lambda:R.choice(['c','d'])
        if g.left<0 or g.owners>3 and not E:
            out=''
            E=E[:]; R.shuffle(E)
            if g.sh and E and g.hit('early',1): out='finalize_domain(dom);'
            for x,t in E: out+=g.fin(x) if t=='o' else g.eat(x)
            return out+('finalize_domain(dom);' if g.sh and not out.startswith('finalize') else '')+' unit'
        if R.random()<.12 and g.n<60:
            h=g.nm('h'); return f'match try_heap_array<u8>(usize(1)) {{ None => {{ {g.rel(E)} }}, Some({h}) => {{ release_heap({h}); {g.go(E)} }}, }}'
        k=R.random(); w=lambda a,b:[(x,t) for x,t in E if x!=a]+b
        if (k<.25 or not E) and g.owners<4:
            i=g.nm('o')[1:]; g.owners+=1; v,pre=g.mk(i); x='o'+i
            if g.al and g.hit('swap',.8) and g.owners<4:
                j=g.nm('o')[1:]; g.owners+=1; v2,pre2=g.mk(j); m=('r','a') if g.kind in('grant','grantdom','onebacking') else ('a',)
                a=pre+pre2+f'let {x} = {v.replace("a"+i,"a@").replace("a"+j,"a"+i).replace("a@","a"+j)}; let o{j} = {v2.replace("a"+j,"a"+i)}; '
                return ONE.format(none=g.rel(E),i=i,body=ONE.format(none=f'deallocate(a{i}, r{i}); '+g.rel(E),i=j,body=a+g.go(E+[(x,'o'),('o'+j,'o')])))
            body=pre+f'let {x} = {v}; '
            return body+g.go(E+[(x,'o')]) if not g.al else ONE.format(none=g.rel(E),i=i,body=body+g.go(E+[(x,'o')]))
        if k<.55 and os_:
            x=R.choice(os_); s=g.nm('s'); z=R.random()
            if z<.3 or not g.fns and z<.6: e=f'U::Full({x})'
            elif z<.45: e=f'give({x})'
            elif z<.6: e=f'maybe({x}, {c()})'
            else: e=f'if ({c()}) {{ U::Full({x}) }} else {{ {g.fin(x)} {R.choice(["U::Nil","U::Num(u8(3))"])} }}'
            extra=g.end(x,g.nm('e')[1:]) if g.hit('twice') else ''
            return f'let {s} = {e}; '+extra+g.go(w(x,[(s,'s')]))
        if ss:
            s=R.choice(ss); z=R.random(); t=g.nm('s')
            if z<.25: return g.eat(s)+g.go(w(s,[]))
            if z<.4 and g.fns: return f'let {t} = same({s}); '+g.go(w(s,[(t,'s')]))
            if z<.65:
                q,y=g.nm('q'),g.nm('z'); f=f'U::Full({q})' if R.random()<.7 else f'{g.fin(q)} U::Nil'
                return f'let {t} = match {s} {{ Nil => {{ U::Num(u8(1)) }}, Num({y}) => {{ U::Num({y}) }}, Full({q}) => {{ {f} }}, }}; '+g.go(w(s,[(t,'s')]))
            if len(ss)>1:
                u=R.choice([x for x in ss if x!=s]); return f'let {t} = if ({c()}) {{ {g.eat(u)} {s} }} else {{ {g.eat(s)} {u} }}; '+g.go([(x,y) for x,y in E if x not in(s,u)]+[(t,'s')])
        if not g.al and R.random()<.5:
            i=g.nm('o')[1:]; v,pre=g.mk(i); return f'loop (i{i} = u8(0)) {{ if (i{i} >= u8(2)) {{ break unit; }} else {{ unit }}; let s{i} = U::Full({v}); {g.eat("s"+i)} continue(i{i} + u8(1)); }}; '+g.go(E)
        return g.go(E)
    def text(g):
        body=g.go([]); e=lambda x:g.end(x,'0'); f=''
        if g.fns and g.r.random()<.3: f=f'fn eat(a: U) -> unit {{ let t = two(a, u8(1)); assert(t < u8(4)); unit }}\nfn two(a: U, n: u8) -> u8 {{ match a {{ Nil => {{ n }}, Num(z) => {{ u8(2) }}, Full(q) => {{ {e("q")} u8(3) }}, }} }}\nfn give(a: {g.T}) -> U {{ U::Full(a) }}\nfn same(a: U) -> U {{ match a {{ Nil => {{ U::Nil }}, Num(z) => {{ U::Num(z) }}, Full(q) => {{ U::Full(q) }}, }} }}\nfn maybe(a: {g.T}, k: bool) -> U {{ if (k) {{ return U::Full(a); }} else {{ unit }}; {e("a")} U::Num(u8(2)) }}\n'
        elif g.fns: f=f'fn eat(a: U) -> unit {{ match a {{ Nil => {{ unit }}, Num(z) => {{ unit }}, Full(q) => {{ {e("q")} unit }}, }} }}\nfn give(a: {g.T}) -> U {{ U::Full(a) }}\nfn same(a: U) -> U {{ a }}\nfn maybe(a: {g.T}, k: bool) -> U {{ if (k) {{ U::Full(a) }} else {{ {e("a")} U::Num(u8(2)) }} }}\n'
        used=f if g.r.random()<.3 or 'two' in f else ''.join(l+'\n' for l in f.split('\n') if l and re.search(r'\b'+l.split('(')[0][3:]+r'\(',body))
        return g.D+f'sum U {{ Nil, Num(u8), Full({g.T}), }}\n'+used+f'fn work(c: bool, d: bool) -> unit {{ {"let dom = lifetime_domain();" if g.sh else ""} {body} }}\nfn main() -> unit {{ work(true, true); work(true, false); work(false, true); work(false, false); unit }}\n'
def one(a):
    N,seed,kinds=a; g=G(seed,kinds); t=g.text(); st='bad' if g.done else 'good'; D=tempfile.mkdtemp(dir='/tmp/sp'); f=D+'/a.nl'; open(f,'w').write(t); out=None
    p=subprocess.run([N,f],capture_output=True,text=True); k=subprocess.run([N,'--check',f],capture_output=True,text=True)
    if (k.returncode==0)!=(p.returncode==0): out=('CHECK-DIFFERS',seed,g.kind,k.stderr[:150]+p.stderr[:150],f)
    if p.returncode==0:
        if st=='bad': out=('FALSE',seed,g.kind,g.fault,f)
        else:
            open(D+'/a.c','w').write(p.stdout); q=subprocess.run(['gcc-14','-std=c17','-O1','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-fno-sanitize-recover=all',D+'/a.c','-o',D+'/a'],capture_output=True,text=True)
            if q.returncode: out=('BADC',seed,g.kind,q.stderr[:300],f)
            else:
                q=subprocess.run([D+'/a'],capture_output=True,text=True)
                if q.returncode: out=('WRONG',seed,g.kind,q.stderr[:300],f)
    code=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); code=code[1] if code else '-'
    if 'INTERNAL' in code or p.returncode not in(0,3,4): out=('INTERNAL',seed,g.kind,p.stderr[:200],f)
    if not out: shutil.rmtree(D)
    return g.kind,st,g.fault if g.done else '-',p.returncode==0,code,out,seed
if __name__=='__main__':
    os.makedirs('/tmp/sp',exist_ok=True); N,s,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); C=collections.Counter(); Q=collections.defaultdict(list); bad=collections.Counter(); J=int(sys.argv[4]) if len(sys.argv)>4 else 4; kinds=sys.argv[5].split(',') if len(sys.argv)>5 else list(K)
    with ThreadPoolExecutor(J) as x:
        for kind,st,fl,ok,code,out,seed in x.map(one,((N,s*1000000+i,kinds) for i in range(n))):
            C[kind,st,'taken' if ok else 'refused']+=1
            if not ok: Q[st,kind if st=='good' else fl,code].append(seed)
            if out:
                bad[out[0]]+=1
                if bad[out[0]]<4: print(*out)
    for k,v in sorted(C.items()): print(*k,v)
    for k,v in sorted(Q.items()): print(*k,len(v),v[:3])
    print('problems',dict(bad))
