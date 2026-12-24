"""#2480 規則 第4版の模型（Track M）。Pankのコンパイラの試験ではない。
検査器が持つ事実は M: ptr値 -> その集合を今持つ束縛、D: 別ノードの組。N: この呼出しの中で加えた値、C: 同じ値。どの文も既定で全部消し（drop）、check() に行のある文だけが残す。
受理したプログラムを、番地を再利用するヒープで動かし、「各地点で、残した事実がすべて真」（J）と I1、I2 を毎手確かめる。
使い方: python3 -I m2480_v4_model.py [本数] [seed] [外す規則]"""
import random,sys
N=int(sys.argv[1]) if len(sys.argv)>1 else 20000
SEED=int(sys.argv[2]) if len(sys.argv)>2 else 1
OFF=sys.argv[3] if len(sys.argv)>3 else ''
class Rej(Exception):pass
class Bad(Exception):pass
ANY='ANY'
class St:
    def __init__(s): s.M={};s.D=set();s.C={};s.O=[0,1];s.R=[set(),set()];s.N=set()
    def cp(s):
        t=St();t.M=dict(s.M);t.D=set(s.D);t.C=dict(s.C);t.O=list(s.O);t.R=[set(r) for r in s.R];t.N=set(s.N);return t
def can(s,v): return s.C.get(v,v)
def diff(s,a,b): return frozenset((a,b)) in s.D and a!=b
def note_rel(s,b,c,params):
    o=s.O[b]
    if o is None:
        for r in s.R:r.add(ANY)
    else: s.R[o].add(c if c in params else ANY)
def drop(s):                    # 表に行の無い文。要約の4と5も「決まらない」
    s.M={};s.D=set();s.N=set();s.C={};s.O=[None,None];s.R=[r|{ANY} for r in s.R]
def flat(s):                    # 「同じ値」を消す前に、名前ごとの所属へ開く
    s.M={v:s.M[can(s,v)] for v in set(s.M)|set(s.C) if can(s,v) in s.M};s.C={};s.D=set();s.N=set()
def carry(s,b,gone):            # 束縛bの集合で解放。goneはcanonの集合かANY
    if OFF=='carry': gone=set(gone)-{ANY}; s.M={v:x for v,x in s.M.items() if v not in gone};return
    s.M={v:x for v,x in s.M.items() if x!=b or (ANY not in gone and all(diff(s,v,g) for g in gone))}
    s.D={d for d in s.D if all(v in s.M for v in d)};s.N&=set(s.M)
def meet(a,b):
    t=a.cp();t.M={v:x for v,x in a.M.items() if b.M.get(v)==x};t.D=a.D&b.D;t.N=a.N&b.N&set(t.M)
    t.C={v:c for v,c in a.C.items() if b.C.get(v)==c}
    t.O=[x if x==y else None for x,y in zip(a.O,b.O)];t.R=[x|y for x,y in zip(a.R,b.R)]
    t.D={d for d in t.D if all(v in t.M for v in d)};return t
def need(s,v,b=None):
    c=can(s,v)
    if c not in s.M or (b is not None and s.M[c]!=b): raise Rej
    return c
def check(bl,s,params):
    for k in bl:
        op=k['op']
        if op=='add':          # 新しいノードは、今所属を持つどのノードとも別（§3.2a）
            s.D|={frozenset((k['v'],v)) for v,x in s.M.items() if x==k['b']};s.N.add(k['v']);s.M[k['v']]=k['b']
        elif op=='copy': s.C[k['v']]=can(s,k['p'])
        elif op=='get': c=need(s,k['p']);s.M[k['v']]=s.M[c]
        elif op=='set':
            if OFF=='setlink': need(s,k['p'])
            else: need(s,k['p'],k['b'])
            if k['q'] is not None: need(s,k['q'],k['b'])
        elif op=='rel':
            c=need(s,k['p'],k['b']);note_rel(s,k['b'],c,params);carry(s,k['b'],{c})
        elif op=='cmp':
            a,b=can(s,k['p']),can(s,k['q']);t=s.cp()
            if a!=b and a in s.M and s.M.get(b)==s.M[a]: t.D.add(frozenset((a,b)))
            t=check(k['ne'],t,params);e=check(k['eq'],s.cp(),params);s=scope(s,meet(t,e))
        elif op=='mut':         # ptrの束縛を loan_write して書き換える。行なし
            if OFF!='mut': drop(s)
        elif op=='cons':        # consume_array: 本文が0〜N回。行なし
            t=s.cp()
            if OFF!='cons': drop(t)
            t=check(k['body'],t,params);o=s
            if OFF=='cons': s=scope(o,meet(o.cp(),t))
            else: s=t;drop(s)
        elif op=='swap':
            s.M={v:1-x for v,x in s.M.items()};s.O.reverse()
        elif op=='loop':
            c0=[can(s,i) for i in k['init']];flat(s);o=s;h=s.cp();h.O=[None,None]
            for v,i in zip(k['ps'],k['init']):
                if i in s.M:h.M[v]=s.M[i]
            if OFF=='same' and len(k['ps'])==2 and c0[0]==c0[1]: h.C[k['ps'][1]]=k['ps'][0]
            while 1:
                k['H']=dict(h.M);t=check(k['body'],h.cp(),params);f={v:x for v,x in t.M.items()}
                new=dict(h.M)
                for v,x in h.M.items():
                    if v in k['ps']: y=t.M.get(can(t,k['next'][k['ps'].index(v)]))
                    elif OFF=='outer' and v not in k['ps']: y=x
                    else: y=t.M.get(can(t,v))
                    if y!=x: del new[v]
                r=[a|b for a,b in zip(h.R,t.R)]
                if new==h.M and r==h.R:break
                h.M=new;h.R=r
            # 出口は先頭だけ。事実は先頭のもの
            s=h
            s.M={v:x for v,x in h.M.items() if v in o.M or v in k['ps']}
        elif op=='call':
            f=k['f'];S=f['sum'];cs=[need(s,a,b) for a,b in zip(k['a'],f['pb'])]
            for i in (0,1):
                g=S['R'][i]
                if g: note=[cs[j] if j is not ANY else ANY for j in g]
                else: note=[]
                for c in note: note_rel(s,i,c,params)
            old=dict(s.M);nm={}
            passed=set(cs)
            for v,x in old.items():
                if v in passed:
                    ys={S['M'].get(j) for j,c in enumerate(cs) if c==v}
                    if len(ys)==1 and None not in ys: nm[v]=ys.pop()
                else:
                    g={cs[j] if j is not ANY else ANY for j in S['R'][x]}
                    ok=ANY not in g and all(diff(s,v,c) for c in g)
                    if OFF=='call': ok=True
                    if ok and x in S['O']: nm[v]=S['O'].index(x)
            s.N&=set(nm);fr=set()
            pre=dict(nm)
            for name,res,new in ((k['v'],S['res'],S['new']),(k['v2'],S['res2'],S['new2'])):
                if res is None: continue
                if new or OFF=='new': fr|={frozenset((name,v)) for v,x in (nm if OFF=='two' else pre).items() if x==res};s.N.add(name)
                nm[name]=res
            s.O=[None if o is None else s.O[o] for o in S['O']]
            s.D={d for d in s.D if all(v in nm for v in d)}|fr;s.M=nm
        k['F']={**s.M};k['D']=set(s.D);k['Cn']=dict(s.C)
    return s
def scope(o,t): t.C={v:c for v,c in t.C.items() if o.C.get(v)==c};t.M={v:x for v,x in t.M.items() if v in o.M};t.D={d for d in t.D if all(v in t.M for v in d)};t.N&=set(t.M);return t
# ---- 実行
class Node: 
    def __init__(n,a,S): n.a=a;n.S=S;n.live=True;n.l=[None,None];n.c=0
class Heap:
    def __init__(h,R): h.R=R;h.free=[];h.n=0;h.all=[];h.fuel=60
    def new(h,S):
        if h.free and h.R.random()<.8:a=h.free.pop()
        else:h.n+=1;a=h.n
        x=Node(a,S);h.all.append(x);return x
def ok(h,F,env,B,D=()):
    for d in D:
        a,b=d
        if env.get(a) is not None and env.get(a) is env.get(b): raise Bad('D '+a)
    for v,b in F.items():
        x=env.get(v)
        if x is not None and not(x.live and x.S is B[b]): raise Bad('J '+v)
    L=[x for x in h.all if x.live];h.all=L
    for x in L:
        for y in x.l:
            if y is not None and not(y.live and y.S is x.S): raise Bad('I1')
    for x in L:
        if x.c!=sum(y is x for z in L for y in z.l): raise Bad('I2')
def setl(x,f,q):
    o=x.l[f]
    if q:q.c+=1
    x.l[f]=q
    if o:o.c-=1
def run(bl,env,B,h):
    for k in bl:
        op=k['op'];h.fuel-=1
        if op=='add': env[k['v']]=h.new(B[k['b']]) if h.R.random()<.9 else None
        elif op=='copy': env[k['v']]=env[k['p']]
        elif op=='get': x=env[k['p']];env[k['v']]=x.l[k['i']] if x else None
        elif op=='set':
            x=env[k['p']];q=env[k['q']] if k['q'] else None
            if x:setl(x,k['i'],q)
        elif op=='rel':
            x=env[k['p']]
            if x and x.c==0:
                if OFF!='out':
                    for i in(0,1):setl(x,i,None)
                x.live=False;x.l=[None,None];h.free.append(x.a)
        elif op=='cmp':
            p,q=env[k['p']],env[k['q']]
            run(k['ne'] if p is None or q is None or p.a!=q.a else k['eq'],env,B,h)
        elif op=='swap':B.reverse()
        elif op=='mut':env[k['p']]=env[k['q']]
        elif op=='cons':
            for _ in range(h.R.randrange(4)):run(k['body'],env,B,h)
        elif op=='loop':
            e=env;vals=[env[i] for i in k['init']]
            while 1:
                e.update(zip(k['ps'],vals));ok(h,k['H'],e,B)
                if h.R.random()<.3 or h.fuel<0:break
                run(k['body'],e,B,h);vals=[e[i] for i in k['next']]
            env.update(zip(k['ps'],vals))
        elif op=='call':
            f=k['f'];e={f'p{j}':env[a] for j,a in enumerate(k['a'])}
            run(f['body'],e,B,h);env[k['v']]=e[f['ret']];env[k['v2']]=e[f['ret2']]
        ok(h,k['F'],env,B,k['D'])
# ---- 生成（検査に通る文だけを足す）
cnt=[0]
def fresh(): cnt[0]+=1;return f'v{cnt[0]}'
def gen(R,s,vis,n,depth,fns,params):
    out=[];vis=list(vis)
    for _ in range(n):
        r=R.random();b=R.randrange(2);p=R.choice(vis) if vis else None;q=R.choice(vis) if vis else None
        if r<.17 or not vis:k=dict(op='add',v=fresh(),b=b)
        elif r<.22:k=dict(op='copy',v=fresh(),p=p)
        elif r<.40:k=dict(op='get',v=fresh(),p=p,i=R.randrange(2))
        elif r<.58:k=dict(op='set',p=p,q=q if R.random()<.7 else None,i=R.randrange(2),b=b if R.random()<.2 else s.M.get(can(s,p),b))
        elif r<.72:k=dict(op='rel',p=p,b=s.M.get(can(s,p),b))
        elif r<.74:k=dict(op='swap')
        elif r<.75:k=dict(op='mut',p=p,q=q)
        elif r<.77 and depth:
            t=s.cp()
            if OFF!='cons':drop(t)
            k=dict(op='cons',body=gen(R,t,vis,R.randint(1,4),depth-1,fns,params)[0])
        elif r<.84 and depth:
            t=s.cp();a,c=can(s,p),can(s,q)
            if a!=c and s.M.get(a) is not None and s.M.get(a)==s.M.get(c):t.D.add(frozenset((a,c)))
            k=dict(op='cmp',p=p,q=q,ne=gen(R,t,vis,R.randint(1,4),depth-1,fns,params)[0],eq=gen(R,s.cp(),vis,R.randint(0,2),depth-1,fns,params)[0])
        elif r<.92 and depth:
            ps=[fresh() for _ in range(R.randint(1,2))];init=[R.choice(vis) for _ in ps];t=s.cp()
            if R.random()<.3:init=[init[0]]*len(ps)
            flat(t);t.O=[None]*2
            for v,i in zip(ps,init):
                if i in t.M:t.M[v]=t.M[i]
            body,w=gen(R,t,vis+ps,R.randint(1,5),depth-1,fns,params)
            k=dict(op='loop',ps=ps,init=init,body=body,next=[R.choice(w) for _ in ps])
        elif fns:
            f=R.choice(fns);a=[]
            for x in f['pb']:
                c=[v for v in vis if s.M.get(can(s,v))==x];a.append(R.choice(c) if c else p)
            k=dict(op='call',f=f,a=a,v=fresh(),v2=fresh())
        else:continue
        try:s2=check([k],s.cp(),params)
        except Rej:continue
        s=s2;out.append(k)
        if 'v' in k:vis.append(k['v'])
        if 'v2' in k:vis.append(k['v2'])
        if k['op']=='loop':vis+=k['ps']
    return out,vis
def mkfn(R,fns):
    while 1:
        pb=[R.randrange(2) for _ in range(R.randint(1,3))];ps=[f'p{j}' for j in range(len(pb))]
        s=St();s.M=dict(zip(ps,pb));body,vis=gen(R,s,ps,R.randint(1,6),2,fns,set(ps))
        s=St();s.M=dict(zip(ps,pb))
        try:t=check(body,s,set(ps))
        except Rej:continue
        ret=R.choice(vis);ret2=R.choice([ret]+[v for v in vis if can(t,v)==can(t,ret)]) if R.random()<.5 else R.choice(vis);J=lambda c:c if c is ANY else int(c[1:])
        return dict(pb=pb,body=body,ret=ret,ret2=ret2,sum=dict(M={j:t.M.get(p) for j,p in enumerate(ps)},res=t.M.get(can(t,ret)),new=can(t,ret) in t.N,res2=t.M.get(can(t,ret2)),new2=can(t,ret2) in t.N,O=t.O,R=[{J(c) for c in r} for r in t.R]))
def main():
    R=random.Random(SEED);st=dict(prog=0,rel=0,loop=0,call=0,cons=0,mut=0,kept=0);bad={}
    def walk(bl):
        for k in bl:
            if k['op']in st:st[k['op']]+=1
            for x in('ne','eq','body'):
                if x in k:walk(k[x])
    for n in range(N):
        cnt[0]=0;fns=[]
        for _ in range(R.randint(0,2)):fns.append(mkfn(R,fns))
        body,_=gen(R,St(),[],R.randint(4,14),2,fns,set())
        try:check(body,St(),set())
        except Rej:continue
        st['prog']+=1;walk(body)
        for t in range(12):
            h=Heap(random.Random(n*100+t))
            try:run(body,{},[object(),object()],h)
            except Bad as e:bad[str(e).split()[0]]=bad.get(str(e).split()[0],0)+1;break
    del st['kept'];print('off='+(OFF or '-'),st,'violating programs',sum(bad.values()),bad)
main()
