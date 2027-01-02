"""段3の審査（#2596、第35回）：要約で決めた呼出しの「後」に、呼ぶ側が知る事の乱数。知り過ぎる方向（終わった根、別の Domain、古い欄の値、外したリンクの先）を主に作る。
呼び先は小さい関数（読む、書く、リンクの先、リンクを付ける／外す、外してから元の先に書く、2つの Domain、組や Option や ref で渡す）。
呼ぶ側は、写し・選んだ物・リンクの先・組の中、の別の道で同じ根に着き、前と後で読み、終え、別の Domain に作り直し、Domain を終える。
prog(種) が1本。stage35.py の py: と同じ入口 cases() も持つ。usage: after35.py 基準 候補 種 本数"""
import random,sys
OP='Option<ptr<Node>>'; NO=OP+'::None'; SM=lambda x:f'{OP}::Some({x})'
T=f'struct Node {{ seal: u8, next: {OP}, last: {OP} }}\nstruct Rest {{ d: LifetimeDomain, v: u8 }}\n'
IDX=lambda o,n:f'let t{n} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let j{n} = loan_read(t{n}) {{ |zz| read(element(array_span(zz), usize({o}))) }}; '
FIN=lambda p,a,n,D:f'let e{n} = loan_exclusive_read({D}) {{ |x| destroy({p}, x) }}; let b{n} = erase_slot<Node>(e{n}); deallocate({a}, b{n}); '
D='ref<read,LifetimeDomain>'; R=lambda n,p,d='d':f'let r{n} = ref_from_ptr(read, {p}, {d}); '; W=lambda n,p,d='d':f'let w{n} = ref_from_ptr(write, {p}, {d}); '
via=lambda f,body,w=0:(W if w else R)(0,'p')+f'match read({"w" if w else "r"}0@{f}) {{ None => {{ u8(1) }}, Some(z) => {{ {body} }}, }} '
L={ # 名前: (仮引数, 本体)
 'rd':('p d',R(1,'p')+'read(r1@seal) '),'wr':('p d',W(1,'p')+'store(w1@seal, u8(250)); u8(1) '),
 'rn':('p d',via('next',R(1,'z')+'read(r1@seal)')),'wn':('p d',via('next',W(1,'z')+'store(w1@seal, u8(250)); u8(1)')),
 'sn':('p q d',W(1,'p')+f'store(w1@next, {SM("q")}); u8(1) '),'cl':('p d',W(1,'p')+f'store(w1@next, {NO}); u8(1) '),
 'cw':('p d',via('next',f'store(w0@next, {NO}); '+W(2,'z')+'store(w2@seal, u8(250)); u8(1)',1)),
 'wc':('p d',via('next',W(2,'z')+f'store(w2@seal, u8(250)); store(w0@next, {NO}); u8(1)',1)),
 'nl':('p d',via('next','let o = read(w0@last); store(w0@next, o); '+W(2,'z')+'store(w2@seal, u8(250)); u8(1)',1)),
 'zn':('p q d',via('next',W(1,'z')+f'store(w1@next, {SM("q")}); u8(1)')),
 't2':('p d q e',R(1,'p')+W(2,'q','e')+'store(w2@seal, u8(250)); read(r1@seal) '),'r2':('p d q e',R(1,'p')+R(2,'q','e')+'let o = read(r1@seal); if (c) { read(r2@seal) } else { o } '),
 'cd':('p q d','if (c) { '+R(1,'p')+'read(r1@seal) } else { '+W(1,'q')+'store(w1@seal, u8(250)); u8(2) } '),
 'cs':('p d',f'if (c) {{ '+R(1,'p')+'read(r1@seal) } else { u8(2) } '),
 'om':('m d','match m { None => { u8(1) }, Some(z) => { '+W(1,'z')+'store(w1@seal, u8(250)); u8(1) }, } '),'or':('m d','match m { None => { u8(1) }, Some(z) => { '+R(1,'z')+'read(r1@seal) }, } '),
 'rk':('j d','match read(j) { None => { u8(1) }, Some(z) => { '+R(1,'z')+'read(r1@seal) }, } '),'wk':('j d','match read(j) { None => { u8(1) }, Some(z) => { '+W(1,'z')+'store(w1@seal, u8(250)); u8(1) }, } '),
 'jq':('v q',f'store(v, {SM("q")}); u8(1) '),'jn':('v d',f'match read(v) {{ None => {{ u8(1) }}, Some(z) => {{ store(v, {NO}); '+W(1,'z')+'store(w1@seal, u8(250)); u8(1) }, } '),
 'jw':('v q d',f'match read(v) {{ None => {{ u8(1) }}, Some(z) => {{ store(v, {SM("q")}); '+W(1,'z')+'store(w1@seal, u8(250)); u8(1) }, } '),
 'cp':('p q d',R(1,'p')+W(2,'q')+'let o = read(r1@next); store(w2@next, o); u8(1) '),
}
TY={'p':'ptr<Node>','q':'ptr<Node>','d':D,'e':D,'m':OP,'j':'ref<read,'+OP+'>','v':'ref<write,'+OP+'>'}
class G:
    def __init__(s,r): s.r=r; s.n=0; s.refs=''; s.F={}   # F: 名前->仮引数の種類
    def k(s): s.n+=1; return s.n
    def call(s,P,doms,own=None):
        """P: 使える ptr の名前。doms: 権利の式の候補（p を受けて式を返す）。own: 前からある Option の変数（無ければ None は定義の中）。返り値は (前置き, 呼出しの式, 後片付け)"""
        r=s.r; f=r.choice([f for f in s.F if own or set(s.F[f])&{'j','v'}<=set(s.refs)]); pre=post=''; A=[]; last=None; kk=None
        for a in s.F[f]:
            if a in 'pq': last=r.choice(P); A.append(last)
            elif a=='m': last=r.choice(P); A.append(SM(last) if r.random()<.85 else NO)
            elif a in 'jv':
                if not own: A.append(a); continue
                last=r.choice(P); n=s.k()
                if own[0] and r.random()<.6: kk=own[0]
                else: kk=f'kk{n}'; pre+=f'let {kk} = {SM(last)}; '; post=kk
                A.append('jj'); rw={'j':'read','v':'write'}[a]
            else: A.append(doms(last))
        e=f'{f}({", ".join(A)}, c)'
        return pre,(f'loan_{rw}({kk}) {{ |jj| {e} }}' if kk else e),post
    def see(s,P,left,O,cd):   # 定義の中。権利は d（時々 e）
        r=s.r; n=s.k(); a=r.random()
        if left<=0: return (r.choice(O) if O else 'u8(1)')+' '
        dm=lambda p:cd.get(p,'d') if r.random()<.97 else r.choice(['d','e'])
        X=r.choice(P); d=dm(X); go=lambda P2=P,O2=O,cd2=cd:s.see(P2,left-1,O2,cd2)
        if a<.5: pre,e,_=s.call(P,dm); return pre+f'let o{n} = {e}; '+go(O2=O+[f'o{n}'])
        if a<.65: return R(f'{n}',X,d)+f'let o{n} = read(r{n}@seal); '+go(O2=O+[f'o{n}'])
        if a<.72: return W(f'{n}',X,d)+f'store(w{n}@seal, u8({r.choice((1,2,250))})); '+go()
        if a<.77: return W(f'{n}',X,d)+f'store(w{n}@{r.choice(("next","last"))}, {r.choice((NO,SM(r.choice(P))))}); '+go()
        if a<.87: return R(f'{n}',X,d)+f'match read(r{n}@{r.choice(("next","last"))}) {{ None => {{ {r.choice(O) if O else "u8(1)"} }}, Some(z{n}) => {{ '+go(P2=P+[f'z{n}']*2,cd2={**cd,f'z{n}':d})+'}, } '
        if a<.93:
            Y=r.choice([p for p in P if cd.get(p,'d')==cd.get(X,'d')]); return f'let y{n} = '+(X if r.random()<.5 else f'if (c) {{ {X} }} else {{ {Y} }}')+'; '+go(P2=P+[f'y{n}'],cd2={**cd,f'y{n}':cd.get(X,'d')})
        if a<.965:   # くり返しの中で呼ぶ。ptr を2つ運んで入れ替える形も
            pre,e,_=s.call(P,dm); Y=r.choice([p for p in P if cd.get(p,'d')==cd.get(X,'d')])
            if r.random()<.5: return pre+f'let o{n} = loop (ix{n} = u8(0), v{n} = u8(0)) {{ if (ix{n} < u8(2)) {{ let t{n} = {e}; continue(ix{n} + u8(1), t{n}); }} else {{ break v{n}; }} }}; '+go(O2=O+[f'o{n}'])
            pre,e,_=s.call([f'a{n}',f'b{n}'],lambda p:d); return pre+f'let o{n} = loop (a{n} = {X}, b{n} = {Y}, ix{n} = u8(0), v{n} = u8(0)) {{ if (ix{n} < u8(3)) {{ let t{n} = {e}; continue(b{n}, a{n}, ix{n} + u8(1), t{n}); }} else {{ break v{n}; }} }}; '+go(O2=O+[f'o{n}'])
        if O: return IDX(r.choice(O),n)+go()
        return go()
def prog(seed):
    r=random.Random(seed); g=G(r); t=T; N=r.sample(list(L),r.randint(2,5))
    for f in N:
        ps=L[f][0].split(); g.F[f]=ps; t+=f'fn {f}({", ".join(p+": "+TY[p] for p in ps)}, c: bool) -> u8 {{ {L[f][1]}}}\n'
    t+=f'fn rd0(p: ptr<Node>, d: {D}, c: bool) -> u8 {{ {L["rd"][1]}}}\n'; g.F['rd0']=['p','d']
    for i in range(r.choice((0,1,1,2,2,3))):
        b=g.see(['p','q'],r.randint(1,4),[],{'q':'e'}); t+=f'fn f{i}(p: ptr<Node>, d: {D}, q: ptr<Node>, e: {D}, c: bool) -> u8 {{ {b}}}\n'; g.F[f'f{i}']=['p','d','q','e']
        if r.random()<.5: b=g.see(['p','q'],r.randint(1,4),[],{}); t+=f'fn h{i}(p: ptr<Node>, q: ptr<Node>, d: {D}, c: bool) -> u8 {{ {b}}}\n'; g.F[f'h{i}']=['p','q','d']
        if r.random()<.6 and set(sum(g.F.values(),[]))&{'j','v'}:
            g.refs=r.choice('vvj'); b=g.see(['p','q'],r.randint(2,5),[],{}); t+=f'fn k{i}(p: ptr<Node>, q: ptr<Node>, '+''.join(f'{a}: {TY[a]}, ' for a in g.refs)+f'd: {D}, c: bool) -> u8 {{ {b}}}\n'; g.F[f'k{i}']=['p','q',*g.refs,'d']; g.refs=''
    ns=['x','y','z'][:r.choice((1,2,2,3,3))]; dom={n:'d1' for n in ns}
    if r.random()<.5: dom[r.choice(ns)]='d2'
    body='let d1 = lifetime_domain(); let d2 = lifetime_domain(); '; have=[]; tail=''; lk={}
    def link(n): L2=[h for h in have if dom[h]==dom[n]]; return SM(r.choice(L2 or have)+'r') if have and r.random()<.7 else NO
    for i,n in enumerate(ns):
        clean=''.join(FIN(x+'r',x+'o',f'{x}{i}',dom[x]) for x in ns[:i])+'finalize_domain(d1); finalize_domain(d2); '
        body+=f'match try_allocate_one<Node>() {{ None => {{ {clean}u8(0) }}, Some(g{n}) => {{ let OneBacking {{ allocation: {n}o, raw: {n}w }} = g{n}; let {n}p = into_slot<Node>({n}w); let {n}r = loan_read({dom[n]}) {{ |s| initialize({n}p, Node {{ seal: u8({i+1}), next: {link(n)}, last: {link(n)} }}, s) }}; '; have.append(n); tail+='}, } '
    al={n:n+'o' for n in ns}; live=list(ns); ptr={n:n+'r' for n in ns}; alt=[]; O=[]; ks=[]; gone=set()
    who=lambda p:next((n for n in ns if p.startswith(n)),ns[0])
    bad=r.random()<.45   # わざと誤る
    for _ in range(r.randint(2,6)):
        k=g.k(); a=r.random(); P=[ptr[n] for n in live]+[p for p in alt if who(p) in live]
        if bad and r.random()<.3: P+=[ptr[n] for n in ns]+alt
        if not P: break
        dv={'d1':'u1','d2':'u2'}
        op=lambda e:''.join(f'loan_read({d}) {{ |{u}| ' for d,u in(('d1','u1'),('d2','u2')) if d not in gone)+e+' }'*(2-len(gone))
        if a<.5:
            pre,e,post=g.call(P,lambda p:dv[dom[who(p)]] if not bad or r.random()<.9 else r.choice(('u1','u2')),[r.choice(ks or ['']) ] if 1 else None); body+=pre+f'let o{k} = {op(e)}; '; O.append(f'o{k}'); ks+=[post] if post else []
        elif a<.55 and len(P)>1:
            p,q=r.choice(P),r.choice(P); pre,e,_=g.call(['a%d'%k,'b%d'%k],lambda x:dv[dom[who(p)]]); body+=pre+f'let o{k} = {op(f"loop (a{k} = {p}, b{k} = {q}, ix{k} = u8(0), v{k} = u8(0)) {{ if (ix{k} < u8(3)) {{ let t{k} = {e}; continue(b{k}, a{k}, ix{k} + u8(1), t{k}); }} else {{ break v{k}; }} }}")}; '; O.append(f'o{k}')
        elif a<.62: p=r.choice(P); body+=f'let o{k} = {op(R(k,p,dv[dom[who(p)]])+f"read(r{k}@seal)")}; '; O.append(f'o{k}')
        elif a<.69: p=r.choice(P); nn=who(p); body+=f'let y{k} = {op(R(k,p,dv[dom[who(p)]])+f"read(r{k}@next)")}; '+f'let o{k} = match y{k} {{ None => {{ u8(1) }}, Some(zz) => {{ {op(R(0,"zz",dv[dom[nn]])+"read(r0@seal)")} }}, }}; '; O.append(f'o{k}')
        elif a<.75: p,q=r.choice(P),r.choice(P); body+=op(W(k,p,dv[dom[who(p)]])+f'store(w{k}@next, {SM(q) if r.random()<.7 else NO})')+'; '
        elif a<.77 and ks: nn=who(r.choice(P)); body+=f'let o{k} = match {r.choice(ks)} {{ None => {{ u8(1) }}, Some(zz) => {{ {op(R(0,"zz",dv[dom[nn]])+"read(r0@seal)")} }}, }}; '; O.append(f'o{k}')
        elif a<.80: n=who(r.choice(P)); body+=f'let {n}y{k} = {ptr[n]}; '; alt.append(f'{n}y{k}')
        elif a<.88 and O: body+=IDX(r.choice(O),k)
        elif a<.97 and live:
            n=r.choice(live); z=r.random(); D0=dom[n]
            body+=f'let e{k} = loan_exclusive_read({D0}) {{ |x| destroy({ptr[n]}, x) }}; '
            if z<.55:
                if r.random()<.6: dom[n]='d1' if D0=='d2' else 'd2'
                if dom[n] in gone: dom[n]=D0
                body+=f'let {n}v{k} = loan_read({dom[n]}) {{ |s| initialize(e{k}, Node {{ seal: u8(2), next: {NO}, last: {NO} }}, s) }}; '; alt=[p for p in alt if who(p)!=n or bad]; ptr[n]=f'{n}v{k}'
            else: body+=f'let b{k} = erase_slot<Node>(e{k}); deallocate({al[n]}, b{k}); '; live.remove(n)
        elif len(gone)==0:
            d=r.choice(('d1','d2'))
            if bad or not any(dom[n]==d for n in live): body+=f'finalize_domain({d}); '; gone.add(d)
    body+=''.join(FIN(ptr[n],al[n],n+'l',dom[n]) for n in live)+''.join(f'finalize_domain({d}); ' for d in('d1','d2') if d not in gone)
    return t+f'export(c) fn go(c: bool) -> u8 {{ {body}{O[-1] if O else "u8(1)"} {tail}}}\nfn main() -> unit {{ unit }}\n'
if __name__=='__main__':
    import subprocess,collections,re
    from concurrent.futures import ThreadPoolExecutor
    if sys.argv[1]=='show': print(prog(int(sys.argv[2]))); sys.exit()
    A,B=sys.argv[1:3]; S,N=int(sys.argv[3]),int(sys.argv[4])
    def ck(k,p): q=subprocess.run([k,'--check','/dev/stdin'],input=p,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1],q.stderr
    def one(i): p=prog(S+i); return S+i,ck(A,p),ck(B,p)
    c=collections.Counter(); w=collections.Counter(); D2=[]
    with ThreadPoolExecutor(4) as ex:
        for i,a,b in ex.map(one,range(N)):
            k='同じ' if a==b else '新しく受理' if b[0]==0 else '失う' if a[0]==0 else '理由が違う'; c[k,'受理' if b[0]==0 else '断る']+=1; w[a[1]]+=1
            if k!='同じ': D2.append((k,i,a[1],b[1]))
    print(dict(c)); print(w.most_common(14)); print(collections.Counter((d[0],d[2],d[3]) for d in D2).most_common(10)); print(D2[:12])
