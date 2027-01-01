#!/usr/bin/env python3
"""くり返しの仮引数を continue で取り替える形の乱数。正解は持たず、通った物を全部 ASan で動かす。
usage: loop34.py 種 本数 NEWLANGC  （show:種 で1本を表示）"""
import sys,random,re,collections; sys.path.insert(0,__file__.rsplit('/',1)[0]); A=sys.argv[1:]; sys.argv=['x']; import wide69 as w, run
from concurrent.futures import ThreadPoolExecutor
HEAD=w.prog(1,False)[0].split('fn cut')[0].split('export(c)')[0]
class G:
    def __init__(s,seed): s.r=random.Random(seed); s.n=0; s.risk=s.r.choice([0,0,.06,.15])
    def nm(s,p): s.n+=1; return f'{p}x{s.n}'
    def val(s): return s.r.choice(['u8(1)','u8(1)','u8(2)','u8(3)']+(['u8(200)'] if s.r.random()<s.risk*2 else []))
    def idx(s,v):
        t=s.nm('t'); return f'let {t} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(0) }}; let {s.nm("g")} = loan_read({t}) {{ |q| read(element(array_span(q), usize({v}))) }}; '
    def split(s,o): n=[s.nm(x) for x in('r','m','u')]; return f'let Claim {{ root: {n[0]}, room: {n[1]}, rule: {n[2]} }} = {o}; ',n
    def whole(s,n,own): x=s.nm('o'); return f'let {x} = '+(f'build({n[0]}, {n[1]}, {n[2]})' if own else f'Claim {{ root: {n[0]}, room: {n[1]}, rule: {n[2]} }}')+'; ',x
    def ops(s,E,P,deep,inloop):
        """E: 今ある持ち主の名前、P: 覚えた ptr。"""
        r=s.r; t=''
        for _ in range(r.choice([0,1,1,2,2,3])):
            i=r.randrange(len(E)); k=r.choice(['read','read','write','remake','fresh','fresh','swap','keep','both','func','sum'])
            if k in('read','write','remake','keep'):
                a,n=s.split(E[i]); t+=a; p=n[0]
                if k=='keep': P.append(n[0])
                elif k=='remake':
                    e,q=s.nm('e'),s.nm('p'); t+=f'let {e} = loan_exclusive_read({n[2]}) {{ |w| destroy({n[0]}, w) }}; let {q} = loan_read({n[2]}) {{ |s| initialize({e}, Letter {{ seal: {s.val()} }}, s) }}; '; n=[q,n[1],n[2]]
                else:
                    if P and r.random()<s.risk*3: p=r.choice(P)
                    elif P and r.random()<.3: p=P[-1]
                    if k=='write': t+=f'loan_read({n[2]}) {{ |s| let w = ref_from_ptr(write, {p}, s); store(w@seal, {s.val()}) }}; '
                    else:
                        v=s.nm('v'); t+=f'let {v} = loan_read({n[2]}) {{ |s| let w = ref_from_ptr(read, {p}, s); read(w@seal) }}; '
                        if r.random()<.6: t+=s.idx(v) if r.random()<.6 else f'let {s.nm("g")} = if ({v} < u8(4)) {{ {s.idx(v)}u8(1) }} else {{ u8(1) }}; '
                a,E[i]=s.whole(n,r.random()<.3); t+=a
            elif k=='fresh':
                z=s.nm('z'); x=s.nm('o'); old=E[i]; f=r.random()<s.risk*.5
                t+=f'let {x} = match open({s.val()}) {{ Vacant => {{ {old} }}, Sealed({z}) => {{ {"" if f else f"let {s.nm(chr(104))} = shut({old}); "}{z} }}, }}; '; E[i]=x
            elif k=='swap' and len(E)>1: j=r.randrange(len(E)); E[i],E[j]=E[j],E[i]
            elif k=='both' and len(E)>1:
                j=(i+1)%len(E); a,n=s.split(E[i]); b,m=s.split(E[j]); t+=a+b
                if r.random()<s.risk*2: h=r.randrange(3); n[h],m[h]=m[h],n[h]
                elif r.random()<.5: n,m=m,n
                a,E[i]=s.whole(n,False); b,E[j]=s.whole(m,False); t+=a+b
            elif k=='func': x=s.nm('o'); t+=f'let {x} = relay({E[i]}); '; E[i]=x
            elif k=='sum' and deep:
                x=s.nm('o'); F=list(E); Q=list(P); y=[E[i]]; a=s.ops(y,Q,deep-1,False); t+=f'let {x} = if ({r.choice(["c","d"])}) {{ {a}{y[0]} }} else {{ {E[i]} }}; '; E[i]=x
        return t
    def sub(s,o): return f'Cabinet::Sealed({o})'
    def end(s,E,risk=True):
        t=''; v=[]
        for o in E:
            if risk and s.r.random()<s.risk*.3: continue
            x=s.nm('h'); v.append(x); t+=f'let {x} = shut({o}); '
        if v and s.r.random()<.5: t+=s.idx(s.r.choice(v))
        return t
    def go(s):
        r=s.r; m=r.choice([1,1,2,2,3]); E=['a','b','f'][:m]; P=[]; t=s.ops(E,P,1,False) if r.random()<.6 else ''
        # 持ち主の仮引数。直和で運ぶ物もある
        kinds=[r.choice(['C','C','S']) for _ in E]; ls=[s.nm('l') for _ in E]; res=r.randrange(m); rest=[]
        outp=P and r.random()<.4; L=[f'{l} = '+(x if k=='C' else s.sub(x)) for l,x,k in zip(ls,E,kinds)]
        pv=s.nm('y')
        if outp: L.append(f'{pv} = {P[-1]}')
        cnt=s.nm('i'); L.append(f'{cnt} = u8(0)'); N=r.choice([1,2,3])
        def leave(F): # break の前に、結果のほかを終える
            return s.end([x for j,x in enumerate(F) if j!=res])+f'break {F[res]};'
        F=list(ls); head=''; tail=''
        for j,k in enumerate(kinds):
            if k=='S':
                # 空なら、ほかを終えて帰る
                z=s.nm('o'); g=[x for h,x in enumerate(F) if h<j or (h>j and kinds[h]=='C')]; q=[x for h,x in enumerate(F) if h>j and kinds[h]=='S']
                head+=f'let {z} = match {F[j]} {{ Vacant => {{ {s.end(g,False)}{"".join(f"let {s.nm(chr(104))} = close({x}); " for x in q)}return u8(0); }}, Sealed(z) => {{ z }}, }}; '; F[j]=z
        Q=([pv] if outp else [])+(P if r.random()<s.risk*3 else []); inv=s.r.random()<.35
        def nxt(F,Q):
            v=[(x if k=='C' else s.sub(x)) for x,k in zip(F,kinds)]
            pt=''
            if outp:
                a,n=s.split(F[0]); pt+=a; c,o=s.whole(n,False); pt+=c; p=n[0] if r.random()>s.risk*2 else pv; F=[o]+F[1:]; v[0]=o if kinds[0]=='C' else s.sub(o); v.append(p)
            return pt+f'continue({", ".join(v)}, {cnt} + u8(1));'
        body=head
        if inv: body+=s.ops(F,list(Q),1,True)
        K=list(F); body+=f'if ({cnt} >= u8({N})) {{ {leave(K)} }} else {{ unit }}; '
        if r.random()<.5: K=list(F); Z=list(Q); a=s.ops(K,Z,0,True); body+=f'if ({r.choice(["c","d"])}) {{ {a}{nxt(K,Z) if r.random()<.75 else leave(K)} }} else {{ unit }}; '
        body+=s.ops(F,Q,1,True)+nxt(F,Q)
        o=s.nm('o'); t+=f'let {o} = loop ({", ".join(L)}) {{ {body} }}; '; E=[o]; t+=s.ops(E,P if r.random()<s.risk*3 else [],1,False)+s.end(E)+'u8(1)'
        for x in reversed(['a','b','f'][:m]):
            g=[y for y in['a','b','f'][:m] if y<x] if x!='f' else ['a','b']
            t=f'match open({s.val()}) {{ Vacant => {{ {"".join(f"let w{y} = shut({y}); " for y in g)}u8(0) }}, Sealed({x}) => {{ {t} }}, }}'
        return HEAD+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {t} }}\nfn main() -> unit {{ unit }}\n'
def prog(seed): return G(seed).go()
if __name__=='__main__':
    if A[0].startswith('show:'): print(prog(int(A[0][5:]))); sys.exit()
    s0,N=int(A[0]),int(A[1]); S=[s0*10**6+i for i in range(N)]
    for k in A[2:]:
        c=collections.Counter(); ex=collections.defaultdict(list)
        with ThreadPoolExecutor(4) as p:
            for s,(q,l,g,r) in zip(S,p.map(lambda s:run.run(k,prog(s)),S)):
                c['受理' if q==0 else '断る '+g]+=1
                if (q==0)!=(l==0): ex['食い違い'].append(s)
                if r and r!='動いた': ex['!!! '+re.sub(r'0x\w+|\d+','',r)[:80]].append(s)
                if q not in(0,3) or 'INTERNAL' in g: ex[f'異常 {q} {g}'].append(s)
        print(k,N,c.most_common(16)); [print('  ',a,len(v),v[:6]) for a,v in ex.items()]
