# 値の上限を次の回へ運ぶくり返しの乱数（#2525 の b）。状態 (a,b) の到達できる集合を u8 で全部数え上げて答えを決める。
# 受理すべき境目を狙うため、安全な形の定数を1つだけ動かし、初めて危険になる値と、その1つ手前の両方を出す。
# python3 bounds.py 開始 終了 newlangc…    誤受理は !!!
import sys,random,subprocess,collections
import numpy as np
from concurrent.futures import ThreadPoolExecutor
class Bad(Exception): pass
OPS={'+':lambda p,q:p+q,'-':lambda p,q:p-q,'*':lambda p,q:p*q,'/':lambda p,q:p//np.maximum(q,1),'%':lambda p,q:p%np.maximum(q,1)}
CMP={'<':np.less,'<=':np.less_equal,'==':np.equal}
def ap(o,p,q,on):
    p,q=np.broadcast_arrays(np.asarray(p,np.int64),np.asarray(q,np.int64)); r=OPS[o](p,q)
    bad=(r<0)|(r>255) if o in'+-*' else q==0
    if (bad&on).any(): raise Bad(o)
    return np.where(on,r,0)
def gen(r):   # constants are kept in a list so that one can be moved
    K=[]
    def k(v): K.append(v); return ('k',len(K)-1)
    near=lambda:r.choice([1,2,3,7,8,15,16,31,60,64,100,127,128,200,254,255,r.randrange(1,256)])
    init=[('n',) if r.random()<.12 else k(r.choice([0,0,0,1,near()])) for _ in 'ab']
    vs=['a','b','x']; S=[]
    if r.random()<.6: S.append(('let','y0',('%','x',k(near())))); vs=['a','b','y0']
    for i in range(r.randrange(1,5)):
        u=r.random(); p=r.choice(vs); q=r.choice(vs) if r.random()<.5 else k(near())
        o=r.choices('+-*/%',[5,2,1,1,5])[0]
        if o in'%/' and r.random()<.9: q=k(near())
        if u<.2 and S:
            S.append(('stop' if r.random()<.6 else 'skip',r.choice(list(CMP)),p,q,r.random()<.5)); continue
        S.append(('let',f'v{i}',(o,p,q))); vs+=[f'v{i}']*2
    nxt=[r.choice(vs),r.choice(vs)]
    if S and S[-1][0]=='let': nxt[r.randrange(2)]=S[-1][1]
    end=r.choice([('at','a',k(near())),('at','b',k(near())),('sum','a','b'),('mul','a',k(near())),('none',)])
    return dict(init=init,S=S,nxt=nxt,end=end,K=K)
def answer(P,K):
    v=lambda e,t:K[t[1]] if isinstance(t,tuple) else e[t]
    seen=np.zeros((256,256),bool); new=np.zeros((256,256),bool)
    A=[np.arange(256) if t[0]=='n' else [K[t[1]]] for t in P['init']]
    if P['init'][0][0]=='n'==P['init'][1][0]: new[np.arange(256),np.arange(256)]=True
    else: new[np.ix_(A[0],A[1])]=True
    X=np.arange(256)
    try:
        while new.any():
            seen|=new; a,b=np.nonzero(new); new=np.zeros((256,256),bool)
            for c in range(0,len(a),2048):
                e={'a':a[c:c+2048,None],'b':b[c:c+2048,None],'x':X[None,:]}; on=np.ones((len(e['a']),256),bool)
                def step(e2,on):
                    f=np.broadcast_to
                    p,q=[f(v(e2,t),on.shape)[on] for t in P['nxt']]; new[p,q]=True
                for s in P['S']:
                    if s[0]=='let': e[s[1]]=ap(s[2][0],v(e,s[2][1]),v(e,s[2][2]),on)
                    else:
                        h=np.broadcast_to(CMP[s[1]](v(e,s[2]),v(e,s[3])),on.shape)^s[4]
                        if s[0]=='skip':   # continue with the state as it was: nothing new to reach
                            pass
                        else:
                            aa,bb=np.broadcast_arrays(e['a'],e['b']); new[np.broadcast_to(aa,on.shape)[on&h],np.broadcast_to(bb,on.shape)[on&h]]=True
                        on=on&~h
                step(e,on)
            new&=~seen
        a,b=np.nonzero(seen); e={'a':a,'b':b}; t=P['end']; on=np.ones(len(a),bool)
        if t[0]=='at' and (e[t[1]]>=v(e,t[2])).any(): raise Bad('index')
        if t[0]=='sum': ap('+',a,b,on)
        if t[0]=='mul': ap('*',e[t[1]],v(e,t[2]),on)
    except Bad as x: return str(x)
    return None
def text(P,K,ty='u8'):
    v=lambda t:f'{ty}({K[t[1]]})' if isinstance(t,tuple) and t[0]=='k' else 'n' if isinstance(t,tuple) else t
    B=''; d=0
    for s in P['S']:
        if s[0]=='let': B+=f'let {s[1]} = {v(s[2][1])} {s[2][0]} {v(s[2][2])}; '
        else:
            y='{ continue(i + usize(1), a, b); }' if s[0]=='skip' or 1 else ''
            if s[0]=='stop': y='{ break R { a: a, b: b }; }'
            c=f'if ({v(s[2])} {s[1]} {v(s[3])}) '; B+=c+('{ unit } else '+y if s[4] else y+' else { unit }')+'; '
    t=P['end']; pre='let R { a, b } = o; '
    if t[0]=='at': m=K[t[2][1]]; U=pre+f'if (len(w) == usize({m})) {{ let g = read(element(w, usize({t[1]}))); unit }} else {{ unit }}; a'
    elif t[0]=='sum': U=pre+'let g = a + b; g'
    elif t[0]=='mul': U=pre+f'let g = {t[1]} * {v(t[2])}; g'
    else: U=pre+'a'
    X='let x = read(element(s, i)); ' if ty=='u8' else f'let x = {ty}(read(element(s, i))); '
    return f'struct R {{ a: {ty}, b: {ty} }}\nfn f(s: span<read,u8>, w: span<read,u8>, n: {ty}) -> {ty} {{ let o = loop (i = usize(0), a = {v(P["init"][0])}, b = {v(P["init"][1])}) {{ if (i < len(s)) {{ {X}{B}continue(i + usize(1), {P["nxt"][0]}, {P["nxt"][1]}); }} else {{ break R {{ a: a, b: b }}; }} }}; {U} }}\nfn main() -> unit {{ unit }}\n'
def pair(seed):
    r=random.Random(seed); P=gen(r); K=P['K']; v=answer(P,K); out=[(P,K,v)]
    if v is None and K:   # the first unsafe value of one constant, and the last safe one
        for j in r.sample(range(len(K)),min(3,len(K))):
            for d in(1,-1):
                L=list(K); lo=None
                for z in(range(K[j]+1,256) if d>0 else range(K[j]-1,-1,-1)):
                    L[j]=z
                    if answer(P,L): lo=z; break
                    if abs(z-K[j])>24 and z%16 and z!=255: continue
                if lo is not None:
                    a=list(K);a[j]=lo;b=list(K);b[j]=lo-d; out+=[(P,a,answer(P,a)),(P,b,answer(P,b))]; break
    return [(seed,text(P,K),v) for P,K,v in out]
def run(K,t):
    q=subprocess.run([K,'--check','/dev/stdin'],input=t,capture_output=True,text=True); return 'OK' if not q.returncode else q.stderr[q.stderr.find('['):q.stderr.find(']')+1]
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p: J=[c for l in p.imap(pair,range(int(sys.argv[1]),int(sys.argv[2])),16) for c in l]
    print(len(J),'cases; safe',sum(v is None for *_,v in J),'unsafe',sum(v is not None for *_,v in J))
    for K in sys.argv[3:]:
        with ThreadPoolExecutor(4) as x: R=list(x.map(lambda c:run(K,c[1]),J))
        c=collections.Counter(('safe' if v is None else 'unsafe',r) for (_,_,v),r in zip(J,R)); print(K,c.most_common(9))
        for (s,t,v),r in zip(J,R):
            if v and r=='OK': print('!!!',s,v); print(t)
