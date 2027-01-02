#!/usr/bin/env python3
"""正解と比べる乱数：真偽、数、くり返し、if、Option、早い return、関数の呼出しを混ぜた小さいプログラム。入力を Python でまねて動かし、範囲外か桁あふれが実際に起きる入力が見つかった物だけを「悪」とする。
usage: truth36.py 種 本数 コンパイラ…｜show 種　　基準と比べず、版ごとに誤受理を数える（#2710、#2713 の教訓）"""
import sys,random,subprocess,collections,os,tempfile,itertools
from concurrent.futures import ThreadPoolExecutor
class Ret(Exception): pass
class Brk(Exception): pass
class Bad(Exception): pass
class Long(Exception): pass
class G:
    def __init__(s,seed): s.r=random.Random(seed); s.n=0; s.fs=[]
    def nm(s,p): s.n+=1; return f'{p}{s.n}'
    # 式は (文字, 評価する関数)
    def num(s,N,small=True):
        r=s.r; k=r.random()
        if k<.3 or not N: c=r.choice([0,1,1,2,2,3,3,4,5]); return f'u8({c})',lambda e:c
        v=r.choice(N)
        if k<.72: return v,lambda e:e[v]
        c=r.choice([2,3,4,4]); return (f'{v} % u8({c})',lambda e:e[v]%c) if k<.9 else (f'{v} / u8({c})',lambda e:e[v]//c)
    def cond(s,N,B,d=0):
        r=s.r; k=r.random()
        if B and k<.35: v=r.choice(B); return v,lambda e:e[v]
        if B and k<.45: v=r.choice(B); return f'!{v}',lambda e:not e[v]
        if d<1 and k<.6:
            a,fa=s.cond(N,B,1); b,fb=s.cond(N,B,1)
            return (f'({{ {a} }}) && ({{ {b} }})',0) if 0 else ((f'{a} && {b}',lambda e:fa(e) and fb(e)) if r.random()<.5 else (f'{a} || {b}',lambda e:fa(e) or fb(e)))
        a,fa=s.num(N[-4:]) if N else s.num(N); b,fb=s.num(N)
        o,f=r.choice([('<',lambda x,y:x<y),('<',lambda x,y:x<y),('<=',lambda x,y:x<=y),('>',lambda x,y:x>y),('==',lambda x,y:x==y),('==',lambda x,y:x==y)])
        return f'{a} {o} {b}',lambda e:f(fa(e),fb(e))
    def block(s,N,B,d,loop=None):
        """文の並びと最後の数。文字と、e を受けて数を返す関数"""
        r=s.r; out=[]; st=[]; N=list(N); B=list(B)
        for _ in range(r.choice([0,1,1,2,2,3]) if d<3 else r.choice([0,0,1])):
            k=r.random(); v=s.nm('v')
            if k<.2:
                c,fc=s.cond(N,B); x,fx=s.num(N); out.append(f'if ({c}) {{ return {x}; }} else {{ unit }};')
                def q(e,fc=fc,fx=fx):
                    if fc(e): raise Ret(fx(e))
                st.append(q)
            elif k<.38 and d<3:
                c,fc=s.cond(N,B); a,fa=s.block(N,B,d+1); b,fb=s.block(N,B,d+1); out.append(f'let {v} = if ({c}) {{ {a} }} else {{ {b} }};')
                def q(e,fc=fc,fa=fa,fb=fb,v=v): e[v]=fa(dict(e)) if fc(e) else fb(dict(e))
                st.append(q); N.append(v)
            elif k<.66 and d<2:
                i,a=s.nm('it'),s.nm('a'); s0,fs=(lambda c:(f'u8({c})',lambda e:c))(r.choice([0,0,0,1])); a0,fa0=s.num(N)
                lim,fl=s.num(N) if r.random()<.35 else (lambda c:(f'u8({c})',lambda e:c))(r.choice([1,2,2,3,4])); M=N+[i,a]
                inn='';fi=None
                if r.random()<.5:
                    c,fc=s.cond(M,B); x,fx=s.num(M); w=r.choice(['return','break']); inn=f'if ({c}) {{ {w} {x}; }} else {{ unit }}; '; fi=(fc,fx,w)
                au,fau=s.num(M); els='';fe=None
                if r.random()<.35:
                    c,fc=s.cond(M,B); x,fx=s.num(M); els=f'if ({c}) {{ return {x}; }} else {{ unit }}; '; fe=(fc,fx)
                x,fx=s.num([i,a]+N[-2:]); out.append(f'let {v} = loop ({i} = {s0}, {a} = {a0}) {{ if ({i} < {lim}) {{ {inn}continue({i} + u8(1), {au}); }} else {{ {els}break {x}; }} }};')
                def q(e,i=i,a=a,fs=fs,fa0=fa0,fl=fl,fi=fi,fau=fau,fe=fe,fx=fx,v=v):
                    E=dict(e); E[i]=fs(e); E[a]=fa0(e)
                    for _ in range(300):
                        if E[i]<fl(E):
                            if fi and fi[0](E):
                                if fi[2]=='return': raise Ret(fi[1](E))
                                e[v]=fi[1](E); return
                            E[i],E[a]=E[i]+1,fau(E)
                        else:
                            if fe and fe[0](E): raise Ret(fe[1](E))
                            e[v]=fx(E); return
                    raise Long
                st.append(q); N.append(v)
            elif k<.78 and s.fs:
                f=r.choice(s.fs); A=[s.cond(N,B) if t=='bool' else s.num(N) for t in f['t']]; out.append(f'let {v} = {f["n"]}({", ".join(a for a,_ in A)});')
                def q(e,f=f,A=A,v=v): e[v]=f['run'](*[g(e) for _,g in A])
                st.append(q); N.append(v)
            elif k<.88:
                b=s.nm('b'); c,fc=s.cond(N,B); out.append(f'let {b} = {c};')
                def q(e,b=b,fc=fc): e[b]=fc(e)
                st.append(q); B.append(b)
            elif d<3:
                o,p=s.nm('o'),s.nm('p'); c,fc=s.cond(N,B); x,fx=s.num(N); a,fa=s.block(N,B,d+1); b,fb=s.block(N+[p],B,d+1)
                out.append(f'let {o} = if ({c}) {{ Option<u8>::Some({x}) }} else {{ Option<u8>::None }}; let {v} = match {o} {{ None => {{ {a} }}, Some({p}) => {{ {b} }}, }};')
                def q(e,fc=fc,fx=fx,fa=fa,fb=fb,p=p,v=v):
                    if fc(e): E=dict(e); E[p]=fx(e); e[v]=fb(E)
                    else: e[v]=fa(dict(e))
                st.append(q); N.append(v)
        x,fx=s.num(N[-3:])
        def run(e):
            for q in st: q(e)
            return fx(e)
        return ' '.join(out+[x]),run
    def fn(s,name):
        t=[s.r.choice(['bool','bool','u8','u8']) for _ in range(s.r.choice([1,2,3]))]; P=[f'{name}_{i}' for i in range(len(t))]
        b,run=s.block([p for p,x in zip(P,t) if x=='u8'],[p for p,x in zip(P,t) if x=='bool'],0)
        def go(*A):
            try: return run(dict(zip(P,A)))
            except Ret as e: return e.args[0]
        s.fs.append(dict(n=name,t=t,run=go)); return f'fn {name}({", ".join(f"{p}: {x}" for p,x in zip(P,t))}) -> u8 {{ {b} }}\n'
def make(seed):
    g=G(seed); r=g.r; T=''.join(g.fn(f'f{k}') for k in range(r.choice([1,1,2]))); f=g.fs[-1]; t=f['t']
    N=[f'x{i}' for i,x in enumerate(t) if x=='u8']; B=[f'x{i}' for i,x in enumerate(t) if x=='bool']
    A=[(f'x{i}',None) if r.random()<.75 else r.choice([('true',True),('false',False)]) if x=='bool' else (lambda c:(f'u8({c})',c))(r.choice([0,1,2,3])) for i,x in enumerate(t)]
    L=r.choice([2,3,4,4,5]); T+=f'fn go({", ".join(f"x{i}: {x}" for i,x in enumerate(t))}) -> u8 {{ let v = f{len(g.fs)-1}({", ".join(a for a,_ in A)}); let a = Array<u8, {L}> {{ {", ".join(["u8(0)"]*L)} }}; loan_read(a) {{ |s| read(element(array_span(s), usize(v))) }} }}\nfn main() -> unit {{ unit }}\n'
    bad=None
    for I in itertools.product(*[(False,True) if x=='bool' else (0,1,2,3,4,5,7,11,255) for x in t]):
        try: v=f['run'](*[x if a[0].startswith('x') else a[1] for a,x in zip(A,I)])
        except Long: continue
        if v>=L: bad=(I,v); break
    return T,bad
def main():
    A=sys.argv[1:]
    if A[0]=='show': t,b=make(int(A[1])); print('悪' if b else '良（見つけた範囲で）',b); print(t); return
    V=A[2:]; D=tempfile.mkdtemp(dir='/dev/shm')
    def one(s):
        t,b=make(s); p=f'{D}/{s}.nl'; open(p,'w').write(t); o=[]
        for c in V:
            try: q=subprocess.run([c,'--check',p],capture_output=True,text=True,timeout=20); o.append('受理' if q.returncode==0 else q.stderr.split('[')[1].split(']')[0] if '[' in q.stderr else 'code%d'%q.returncode)
            except subprocess.TimeoutExpired: o.append('時間')
        os.unlink(p); return s,bool(b),o
    with ThreadPoolExecutor(os.cpu_count()) as e: Z=list(e.map(one,range(int(A[0]),int(A[0])+int(A[1]))))
    os.rmdir(D)
    for j,c in enumerate(V):
        W=[s for s,b,o in Z if b and o[j]=='受理']; L=[s for s,b,o in Z if not b and o[0]=='受理'!=o[j]]
        print(c,'!!! 誤受理',len(W),W[:8],'失う',len(L),L[:5],'新しい',sum(not b and o[j]=='受理'!=o[0] for s,b,o in Z),collections.Counter(('悪' if b else '良',o[j]) for s,b,o in Z).most_common(7))
main()
