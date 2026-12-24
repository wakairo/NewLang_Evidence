# rfz.py に、書き換わる真偽・Option・配列の要素、直和で運ぶ確認、loop が運ぶ引数、小さい整数とshiftを足す。
import rfz; from rfz import *
rfz.PRE+="""enum_placeholder
"""
rfz.PRE=rfz.PRE.replace("enum_placeholder\n","fn setb(w: ref<write,bool>, v: bool) -> unit { store(w, v) }\nfn seto(w: ref<write,Option<usize>>, v: Option<usize>) -> unit { store(w, v) }\nfn bump(w: ref<write,Option<usize>>, v: usize) -> unit { match w { None => { unit }, Some(p) => { store(p, v) }, } }\n")
class H(G):
    def __init__(s,seed): super().__init__(seed); s.extra=False
    def elem(s,x): return f'let ZZ = loan_read(a) {{ |r| read(element(array_span(r), {x})) }};'.replace('ZZ',s.f('z'))
    def stmt(s,sc,d):
        if d<3 and s.r.random()<.4: return s.carry(sc,d)
        return super().stmt(sc,d)
    def carry(s,sc,d):
        r=s.r; a,fa=s.atom(sc); b,fb=s.atom(sc); t=r.randrange(7); el=lambda e,x:(_ for _ in ()).throw(Viol('elem')) if x>=N else None
        q=s.f('q'); u=s.f('u')
        lim=r.choice((f'usize({N})',)); 
        if t==0: # 真偽の局所
            other,fo=s.cond(sc) ; m=r.randrange(5); w=''
            wr=lambda e,v:v
            if m==1: w=f'loan_write({u}) {{ |w| store(w, true) }}; '; wr=lambda e,v:True
            if m==2: w=f'if (on) {{ loan_write({u}) {{ |w| setb(w, true) }} }} else {{ unit }}; '; wr=lambda e,v:True if e['on'] else v
            if m==3: w=f'let {q} = {other}; loan_write({u}) {{ |w| store(w, {q}) }}; '; wr=lambda e,v:fo(e)
            if m==4: w=f'if ({other}) {{ loan_write({u}) {{ |w| store(w, false) }} }} else {{ unit }}; '; wr=lambda e,v:False if fo(e) else v
            def h(e):
                if wr(e,fa(e)<N): el(e,fa(e))
            return f'let {u} = {a} < {lim}; {w}if ({u}) {{ {s.elem(a)} unit }} else {{ unit }};',h
        if t<=2: # Option の局所。中身と、札が運ぶ確認の両方
            m=r.randrange(7); w=''; wr=lambda e,v:v; bad=r.random()<.5
            if m==1: w=f'loan_write({u}) {{ |w| store(w, Option<usize>::Some({b})) }}; '; wr=lambda e,v:fb(e)
            if m==2: w=f'loan_write({u}) {{ |w| bump(w, {b}) }}; '; wr=lambda e,v:None if v is None else fb(e)
            if m==3: w=f'if (on) {{ loan_write({u}) {{ |w| seto(w, Option<usize>::Some({b})) }} }} else {{ unit }}; '; wr=lambda e,v:fb(e) if e['on'] else v
            if m==4: w=f'loan_write({u}) {{ |w| match w {{ None => {{ store(w, Option<usize>::Some({b})) }}, Some(p) => {{ store(p, {b}) }}, }} }}; '; wr=lambda e,v:fb(e)
            if m==5: w=f'if (on) {{ loan_write({u}) {{ |w| store(w, Option<usize>::None) }} }} else {{ unit }}; '; wr=lambda e,v:None if e['on'] else v
            if m==6: w=f'loop (g = u8(0)) {{ if (g < u8(2)) {{ match {u} {{ None => {{ unit }}, Some(zz) => {{ {s.elem("zz")} unit }}, }}; loan_write({u}) {{ |w| bump(w, {b}) }}; continue(g + u8(1)); }} else {{ break unit; }} }}; '
            y=r.choice((a,q)); 
            def h(e):
                v=fa(e) if fa(e)<N else None
                if m==6 and v is not None: el(e,fb(e)); v=fb(e)
                v=wr(e,v)
                if v is not None: el(e,v if y==q else fa(e))
            return f'let {u} = if ({a} < {lim}) {{ Option<usize>::Some({a}) }} else {{ Option<usize>::None }}; {w}match {u} {{ None => {{ unit }}, Some({q}) => {{ {s.elem(y)} unit }}, }};',h
        if t==3: # 添字の配列
            c,fc=s.atom(sc); ix=r.choice((0,1)); m=r.randrange(4); w=''; ar=s.f('ar')
            def h(e):
                L=[fa(e) if fa(e)<N else 0,0]
                M=list(L)
                if m==1: M[0]=fb(e)
                if m==2: M[1]=fb(e)
                if m==3 and fc(e)<2: M[fc(e)]=fb(e)
                el(e,(M if keep else L)[ix])
            keep=r.random()<.7; src=ar if keep else ar+'c'
            if m in(1,2): w=f'loan_write({ar}) {{ |r| store(element(array_span(r), usize({m-1})), {b}) }}; '
            if m==3: w=f'if ({c} < usize(2)) {{ loan_write({ar}) {{ |r| store(element(array_span(r), {c}), {b}) }} }} else {{ unit }}; '
            return f'let {q} = if ({a} < {lim}) {{ {a} }} else {{ usize(0) }}; let {ar} = Array<usize,2>{{{q}, usize(0)}}; let {ar}c = {ar}; {w}let {u} = loan_read({src}) {{ |r| read(element(array_span(r), usize({ix}))) }}; {s.elem(u)}',h
        if t==4 and s.nl==0: # loop が値と確認を運ぶ
            m=r.randrange(4); g=s.f('g'); nx={0:q,1:b,2:f'if (on) {{ {q} }} else {{ {b} }}',3:f'if ({b} < {lim}) {{ {b} }} else {{ {q} }}'}[m]
            fnx=lambda e,v:{0:v,1:fb(e),2:v if e['on'] else fb(e),3:fb(e) if fb(e)<N else v}[m]
            chk=r.random()<.4
            def h(e):
                v=fa(e) if fa(e)<N else 0
                for i in range(3):
                    if not chk or v<N: el(e,v)
                    v=fnx(e,v)
                if post: el(e,v)
            post=r.random()<.3
            use=f'if ({q} < {lim}) {{ {s.elem(q)} unit }} else {{ unit }};' if chk else s.elem(q)
            return f'let {u} = if ({a} < {lim}) {{ {a} }} else {{ usize(0) }}; let {u}e = loop ({g} = usize(0), {q} = {u}) {{ if ({g} < usize(3)) {{ {use} let {u}n = {nx}; continue({g} + usize(1), {u}n); }} else {{ break {q}; }} }}; {s.elem(u+"e") if post else ""}',h
        if t==5: # u8 の和・shift・変換
            k1=r.choice((1,2,3,4,8,100,200,255)); k2=r.choice((1,2,3,4,50,56,255)); sh=r.choice((0,1,2,6,7)); o=r.choice(('+','-','>>','/','%'))
            def h(e):
                x=fa(e)
                if x>k1: return
                if o=='+': y=x+k2; bad=y>255
                elif o=='-': y=k2-x; bad=y<0
                elif o=='>>': y=x>>sh; bad=False
                elif o=='/': y=x//k2; bad=False
                else: y=x%k2; bad=False
                if bad: raise Viol('u8')
                el(e,y)
            ex={'+':f'{q} + u8({k2})','-':f'u8({k2}) - {q}','>>':f'{q} >> usize({sh})','/':f'{q} / u8({k2})','%':f'{q} % u8({k2})'}[o]
            return f'if ({a} <= usize({k1})) {{ let {q} = u8({a}); let {u} = {ex}; let {u}s = usize({u}); {s.elem(u+"s")} unit }} else {{ unit }};',h
        # 確認を返す関数の結果で分岐し、間で局所を書く
        c=r.choice(s.cells); m=r.random()<.5
        def h(e):
            v=e[c]; ok=v<N
            if m: e[c]=fb(e)
            if ok: el(e,e[c] if y==c else v)
        y=r.choice((c,q))
        return f'let {q} = {c}; let {u} = below({q}, {lim}); '+(f'loan_write({c}) {{ |w| store(w, {b}) }}; ' if m else '')+f'if ({u}) {{ {s.elem(y)} unit }} else {{ unit }};',h
rfz.G=H
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    with cf.ProcessPoolExecutor(4) as ex: R=list(ex.map(rfz.job,range(a,b),chunksize=32))
    for k,v in collections.Counter(x[1:] if x[1]!='FALSE' else ('FALSE',) for x in R).most_common(22): print(v,*k)
    print('FALSE',[x for x in R if x[1]=='FALSE'][:8]); print('CRASH',[x for x in R if x[1]=='CRASH'][:5])
