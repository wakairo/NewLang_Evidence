"""`x <= a / y` の後の `x * y` と、商・余りの範囲に絞った乱数。実行器は signfuzz.py の物。
商が片方の腕だけで動く形、くり返しで運ぶ形、因子を入れ替えた形、符号付きを混ぜる。
使い方: python3 quotfuzz.py newlangc 開始 終了"""
import random,subprocess,sys,os,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
from signfuzz import G,R
I8='I8' in os.environ   # 符号付きだけ。符号の守りを、抜く、後に置く、片方の腕だけに置く
class Q(G):
    def __init__(s,k):
        super().__init__(k); s.T='i8' if I8 else s.r.choice(['u8','u8','u16','i8']); s.cells=[]; s.W=None
    def make(s):
        r=s.r; T=s.T; V=lambda n:('v',n); K=lambda c:('c',c,T); o=[]; x,y,z=r.sample(s.p,3)
        L=lambda op,a,b:(lambda n:(o.append(('let',n,('op',op,a,b,T))),V(n))[1])(s.name())
        g=lambda *c:o.append(('guard',c))
        lo=0 if T[0]=='u' else r.choice([0,-1,-5,0])
        num=V(z) if r.random()<.6 else K(r.choice([R[T][1],100,50,R[T][1]//2]))
        den=V(y) if r.random()<.8 else K(r.choice([1,2,3,7,10]))
        if r.random()<(.5 if I8 else .92) and den[0]=='v': g(r.choice(['>','>=']),den,K(r.choice([0,1,1,2])))
        late=[]
        if T[0]=='i':
            for w in(V(z),V(x)):
                if r.random()<(.75 if I8 else .8): (late.append(('>=',w,K(lo))) if I8 and r.random()<.4 else g('>=',w,K(lo)))
            if I8 and r.random()<.5 and den[0]=='v': g(*r.choice([('<',den,K(0)),('>',den,K(0)),('==',den,K(-1)),('>=',den,K(-3)),('<',V(x),den)]))
        m=r.random()
        if m<.45: q=L('/',num,den)
        elif m<.7:   # 片方の腕でだけ割る
            n=s.name(); d=s.name(); c=s.cond([(p,T) for p in s.p],T); oth=r.choice([K(0),K(0),K(1),V(x),V(z),den])
            A=([('let',d,('op','/',num,den,T))],V(d)); B=([],oth)
            if r.random()<.5: A,B=B,A
            o.append(('if',n,c,A,B)); q=V(n)
        elif m<.85:  # くり返しで商を運ぶ
            n,i,a,d=s.name(),s.name(),s.name(),s.name()
            o.append(('loop',n,i,a,K(0),r.choice([K(0),K(0),K(1),V(x)]),'<',K(r.choice([1,2,3])),([('let',d,('op','/',num,den,T))],V(d)),'+',1,a)); q=V(n)
        else: q=L(r.choice('/%'),num,den)
        if r.random()<.3: q=L(r.choice('+-*'),q,K(r.choice([1,1,2])))
        if r.random()<.25 and den[0]=='v': g(r.choice(['<','<=']),den,V(x))
        f=V(x)
        g(*r.choice([('<=',f,q),('<=',f,q),('<',f,q),('>=',q,f),('>',q,f),('<=',q,f),('<=',f,num),('==',f,q)]))
        for w in late: g(*w)
        if r.random()<.3: f=r.choice([q,L('+',f,K(1)),f])
        e=r.choice([den,den,den,den,V(y),num]); p=L('*',*((f,e) if r.random()<.5 else (e,f)))
        if r.random()<.6: p=L(*r.choice([('-',num,p),('+',p,K(1)),('-',p,V(x)),('+',p,V(r.choice(s.p)))]))
        if r.random()<.3: w=L('%',num,den); p=L('+',p,w)
        s.f=(o,p); return s
if __name__=='__main__':
    exe,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); tmp=tempfile.mkdtemp()
    def one(k):
        g=Q(k).make(); f=f'{tmp}/{k}.nl'; open(f,'w').write(g.src()); q=subprocess.run([exe,'--check',f],capture_output=True,text=True,timeout=60); os.remove(f); return k,q.returncode,q.stderr,g.try_(k)
    n=collections.Counter()
    with ThreadPoolExecutor(3) as ex:
        for k,c,e,w in ex.map(one,range(a,b)):
            n['受理' if c==0 else '断る' if c in(1,2,3) else 'abort']+=1
            if c not in(0,1,2,3): print('!!! 異常',k,c,flush=True)
            if c==0 and w[0]=='BAD': n['誤受理']+=1; print('!!! 誤受理',k,w[1],flush=True)
            if c==0 and w[0]=='ok' and w[1]: n['受理して最後まで動いた']+=1
            if c in(1,2,3) and w[0]=='ok': n['壊れないのに断る']+=1
            if c in(1,2,3) and 'PRECISION' not in e and 'RANGE' not in e and 'ZERO' not in e: n[e.split('[')[1].split(']')[0] if '[' in e else e[:60]]+=1
    print(a,b,dict(n))
