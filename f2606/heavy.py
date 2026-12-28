"""仕事の上限の近くまで証明を探す関数の乱数。合否、診断、Cを基準と1字ずつ比べる。
python3 heavy.py 種 本数 基準 候補…   （NLMIX＝Tの mix.py のあるフォルダ。track-t-memo の archive/cycle19-scale）
Tの h2（数えて、割って、掛け算で場所を作る）の形を中心に、数える、割る、行と列、二分、早い戻りを重ねる。呼ぶ関数を持つ物も作る。"""
import sys,os,random,subprocess,tempfile,collections,time
from concurrent.futures import ProcessPoolExecutor
sys.path.append(os.environ.get('NLMIX','.')); import mix
def rows(r,g,V):
    w,h,x=g.new('w'),g.new('h'),g.new('x'); c=V[-1]; a=r.choice(V); b=r.choice(V+[c]*3); o=[f'let {w} = {r.choice([c,c,a])};']
    if r.random()<.93: o.append(f'if ({w} == usize(0)) {{ return {r.choice(["usize(1)",a,"len(s)"])}; }} else {{ unit }};')
    o.append(f'let {h} = len(s) / {w};'); q=[f'{a} >= {w}',f'{b} >= {h}']
    if r.random()<.1: q.pop(r.randrange(2))
    r.shuffle(q); o.append(f'if ({" || ".join(q)}) {{ return {r.choice(["usize(2)",a,w])}; }} else {{ unit }};')
    o.append(f'let {x} = {r.choice([f"{b} * {w}",f"{w} * {b}"])} + {a};' if r.random()<.8 else f'let {x} = {b} * {w};')
    o.append(f'store(element(s, {x}), u8(1));'); V+=[w,h,x]; return o
def prog(seed):
    r=random.Random(seed); g=mix.G(r); T=[]; n=r.choice([1,1,1,2,3]); g.own=[False]*n
    for i in range(n):
        V=['a','len(s)']; o=[]
        for _ in range(r.choice([1,1,1,2])): 
            k=len(o)
            while len(o)==k:
                q=g.step(V,0,[],False)
                if any('loop' in z for z in q): o+=q
        o+=rows(r,g,V)
        if r.random()<.3: o+=g.step(V,i,[],False)
        if r.random()<.15: o+=rows(r,g,V)
        if i and r.random()<.7: o.insert(r.randrange(len(o)) if r.random()<.2 else len(o),f'let z{i} = h{r.randrange(i)}(s, {r.choice(["a","len(s)"])});')
        T.append(f'fn h{i}(s: span<write,u8>, a: usize) -> usize {{\n    '+'\n    '.join(o)+f'\n    {r.choice(V)}\n}}')
    return '\n'.join(T)+'\nfn main() -> unit { unit }\n'
def one(j):
    s,K=j; t=prog(s); R=[]
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(t); h.flush()
        for k in K:
            z=time.time(); q=subprocess.run([k,h.name],capture_output=True); R.append((q.returncode,q.stderr,q.stdout,time.time()-z))
    return s,t,R
if __name__=='__main__':
    s,N=int(sys.argv[1]),int(sys.argv[2]); K=sys.argv[3:]; c=collections.Counter(); T=[0]*len(K); shown=0
    with ProcessPoolExecutor(4) as ex:
        for s,t,R in ex.map(one,[(s+i,K) for i in range(N)],chunksize=8):
            b=R[0]; c['基準が通す']+=not b[0]; c['計']+=1
            for i,q in enumerate(R):
                T[i]+=q[3]; k=os.path.basename(os.path.dirname(K[i]))
                if q[0]<0 or q[0]>3: c[k+' 異常']+=1; print('異常',k,s,q[0])
                if q[0] and not b[0]: c[k+' 失う']+=1; print('失う',k,s,q[1][:120])
                elif b[0] and not q[0]: c[k+' 新しく通る']+=1; print('新',k,s)
                elif q[1]!=b[1]: c[k+' 診断違う']+=1
                elif q[2]!=b[2]: c[k+' C違う']+=1
    print(dict(c),'秒',[round(x) for x in T])
