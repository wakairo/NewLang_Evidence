#!/usr/bin/env python3
"""重なり方の違う呼出しを、同じ関数へ続けて3〜6回並べる乱数（行13-1・13-2、答えの使い回しを見る）。正解は全部の c, e の組を Python で動かして付ける。
usage: wayseq36.py 種 本数 基準 候補…"""
import random,subprocess,sys,itertools,collections
from concurrent.futures import ThreadPoolExecutor
def gen(seed):
    r=random.Random(seed); F=[]
    for k in range(2):                       # 関数：p: S を書く、q: u8 を書く、x: u8 を読む
        B=[]
        for _ in range(r.randint(1,4)):
            B.append(r.choice([('set',r.choice('abq'),r.choice([1,2,3,200])),('copy',r.choice('abq'),r.choice('abqx')),('inc',r.choice('abq'),r.choice('abqx'))]))
        F.append((B,r.choice('abqx')))
    L=[]
    for _ in range(r.randint(3,6)):
        L.append(('call',r.randrange(3),r.choice('vu'),r.choice(['va','vb','ua','ub','m']),r.choice(['va','vb','ua','ub','m'])) if r.random()<.75 else ('set',r.choice(['va','vb','ua','ub','m']),r.choice([1,2,3,200])))
    cond=[r.random()<.25 for _ in L]; return F,L,cond,r.choice(['va','vb','ua','ub','m','k'])
def body(B):
    n={'a':'p@a','b':'p@b','q':'q','x':'x'}; o=[]
    for t in B:
        if t[0]=='set': o.append(f'store({n[t[1]]}, u8({t[2]}));')
        elif t[0]=='copy': o.append(f'{{ let t = read({n[t[2]]}); store({n[t[1]]}, t) }};')
        else: o.append(f'{{ let t = read({n[t[2]]}); store({n[t[1]]}, if (t < u8(3)) {{ t + u8(1) }} else {{ t }}) }};')
    return ' '.join(o),n
def text(P):
    F,L,C,end=P; s='struct S { a: u8, b: u8 }\n'
    for i,(B,ret) in enumerate(F):
        b,n=body(B); s+=f'fn f{i}(p: ref<write,S>, q: ref<write,u8>, x: ref<read,u8>) -> u8 {{ {b} read({n[ret]}) }}\n'
    s+='fn f2(p: ref<write,S>, q: ref<write,u8>, x: ref<read,u8>) -> u8 { f0(p, q, x) }\n'
    N={'va':'v@a','vb':'v@b','ua':'u@a','ub':'u@b','m':'m'}; o='let k0 = u8(1); '
    for j,(t,c) in enumerate(zip(L,C)):
        x=f'f{t[1]}({t[2]}, {N[t[3]]}, {N[t[4]]})' if t[0]=='call' else f'{{ store({N[t[1]]}, u8({t[2]})); k{j} }}'
        o+=f'let k{j+1} = if (c) {{ {x} }} else {{ k{j} }}; ' if c else f'let k{j+1} = {x}; '
    o+=f'read({N[end]})' if end!='k' else f'k{len(L)}'
    return s+f'export(c) fn go(c: bool) -> u8 {{ let sv = S {{ a: u8(1), b: u8(2) }}; let su = S {{ a: u8(2), b: u8(1) }}; let sm = u8(1); let n = loan_write(sv) {{ |v| loan_write(su) {{ |u| loan_write(sm) {{ |m| {o} }} }} }}; let l = Array<u8,4>{{u8(1), u8(2), u8(3), u8(4)}}; loan_read(l) {{ |y| read(element(array_span(y), usize(n))) }} }}\nfn main() -> unit {{ unit }}\n'
def run(P,c):
    F,L,C,end=P; M={'va':1,'vb':2,'ua':2,'ub':1,'m':1}; k=1
    for t,cd in zip(L,C):
        if cd and not c: continue
        if t[0]=='set': M[t[1]]=t[2]; continue
        B,ret=F[0 if t[1]==2 else t[1]]; n={'a':t[2]+'a','b':t[2]+'b','q':t[3],'x':t[4]}
        for s in B:
            if s[0]=='set': M[n[s[1]]]=s[2]
            elif s[0]=='copy': M[n[s[1]]]=M[n[s[2]]]
            else: y=M[n[s[2]]]; M[n[s[1]]]=y+1 if y<3 else y
        k=M[n[ret]]
    return M[end] if end!='k' else k
def one(seed):
    P=gen(seed); t=text(P); bad=any(run(P,c)>3 for c in(0,1)); R=[]
    for v in V:
        q=subprocess.run([v,'--check','/dev/stdin'],input=t,capture_output=True,text=True); R.append('受理' if not q.returncode else (q.stderr.split('[')+['?'])[1].split(']')[0])
    return seed,bad,R
if __name__=='__main__':
    if sys.argv[1]=='show': print(text(gen(int(sys.argv[2])))); sys.exit()
    V=sys.argv[3:]; a=int(sys.argv[1]); 
    with ThreadPoolExecutor(4) as e: X=list(e.map(one,range(a,a+int(sys.argv[2])),chunksize=16))
    print(len(X),'悪',sum(x[1] for x in X))
    for i,v in enumerate(V):
        W=[x[0] for x in X if x[1] and x[2][i]=='受理']; l=[x[0] for x in X if x[2][0]=='受理'!=x[2][i]]
        print(v,'!!! 誤受理',len(W),W[:5],'失う',len(l),l[:5],collections.Counter((('悪' if x[1] else '良'),x[2][i]) for x in X).most_common(6))
