"""種類の多い sum（PR 2607）の乱数。python3 sum64.py newlangc 本数 種 [基準]
2〜64種類の sum の値を、いくつかの道で作って合わせ、関数やくり返しや ref や要約を通し、腕の中で中身に1を足す（端の値ならあふれる）、または引く。
種類の番号は、16、32だけ離れた組を多く選ぶ。受理したのに、悪い入力があれば !!!"""
import sys,random,subprocess,tempfile,collections,re
from concurrent.futures import ProcessPoolExecutor
def one(j):
    k,b,seed=j; r=random.Random(seed); N=r.choice([2,5,16,17,31,32,33,34,40,48,63,64,64,64]); a=r.randint(1,N)
    near=[x for x in(a,a+16,a-16,a+32,a-32,a+1,a+48,1,N,32,33,r.randint(1,N),r.randint(1,N)) if 1<=x<=N]
    pay={v:r.random()<.7 for v in range(1,N+1)}; 
    for v in near: pay[v]=pay[v] or r.random()<.7
    # 道ごとの値：(種類, 中身)  中身 s=小さい、n=何でもよい、g=3以上
    P=[(r.choice(near),r.choice('ssssgn')) for _ in range(r.randint(1,4))]
    C=lambda v,x:f'V::T{v}' if not pay[v] else f'V::T{v}('+{'s':'q','n':'n','g':'g'}[x]+')'
    pre='let q = n % usize(9); let g = if (n < usize(3)) { usize(3) } else { n }; '
    e=C(*P[0])
    for i,p in enumerate(P[1:]): e=f'if (m == usize({i+1})) {{ {C(*p)} }} else {{ {e} }}'
    via=r.choice(['let','call','loop','ref','fun','two','store','out','out'])
    D='sum V { '+' '.join((f'T{v}(usize),' if pay[v] else f'T{v},') for v in range(1,N+1))+' }\nfn id(v: V) -> V { v }\n'
    D+=f'fn mk(n: usize, m: usize) -> V {{ {pre}{e} }}\nfn wr(w: ref<write,V>, n: usize, m: usize) -> unit {{ {pre}let z = {e}; store(w, z) }}\n'
    D+='fn out(v: V) -> usize { match v { '+' '.join(f'T{v}(x) => {{ x }},' if pay[v] else f'T{v} => {{ usize({v}) }},' for v in range(1,N+1))+' } }\n'
    e0=C(P[0][0],'s')                       # 同じ形で中身が全部小さい物。使い回しが取り違えると、後の答えも小さいことになる
    for i,p in enumerate(P[1:]): e0=f'if (m == usize({i+1})) {{ {C(p[0],"s")} }} else {{ {e0} }}'
    get={'out':f'{pre}let v0 = {e0}; let v = {e}; let r0 = out(v0); let r = out(v); r + usize(1) ','let':f'{pre}let v = {e}; ','call':f'{pre}let v0 = {e}; let v = id(v0); ','fun':'let v = mk(n, m); ','two':f'let v0 = mk(n, m); let v = if (m == usize(77)) {{ mk(n, usize(0)) }} else {{ v0 }}; ',
     'loop':f'{pre}let v0 = {e}; let v = loop (i = usize(0), w = v0) {{ if (i >= usize(2)) {{ break w; }} else {{ unit }}; continue(i + usize(1), w); }}; ',
     'ref':f'{pre}let v = {e}; ','store':f'let v = V::T{near[0]}{"(n)" if pay[near[0]] else ""}; loan_write(v) {{ |w| wr(w, n, m) }}; '}[via]
    # 腕：危ない操作をいくつかの種類だけに置く。残りは0
    ops={v:r.choice(['add','add','sub','ok']) for v,_ in P if pay[v]}       # 来ない種類の腕に危ない操作を置くと、正しくても断られる
    if r.random()<.03: ops={v:'add' for v in range(1,N+1) if pay[v]}
    rd=(lambda x:f'read({x})') if via=='ref' else (lambda x:x)
    arm=lambda v:(f'T{v} => {{ usize({v}) }},' if not pay[v] else f'T{v}(x) => {{ '+{'add':f'{rd("x")} + usize(1)','sub':f'{rd("x")} - usize(3)','ok':rd('x')}[ops.get(v,'ok')]+' },')
    order=list(range(1,N+1)); r.random()<.3 and r.shuffle(order)
    M='match %s { '+' '.join(map(arm,order))+' }'
    miss=r.random()<.04
    if via=='out': miss=False
    if miss: M='match %s { '+' '.join(map(arm,order[:-1]))+' }'
    T=D+f'fn top(n: usize, m: usize) -> usize {{ {get}'+('' if via=='out' else f'loan_read(v) {{ |w| {M%"w"} }}' if via=='ref' else M%'v')+' }\nfn main() -> unit { unit }\n'
    bad=miss
    for v,x in P:
        # 道0は m がほかのどれでもない時、道i は m==i。最後に書いた条件が外側なので、どの道も来る
        if pay[v]:
            o=ops.get(v,'ok'); bad|=(o=='add' and x in 'ng') or (o=='sub' and x in 'sn')
    if via=='out': bad=any(pay[v] and x!='s' for v,x in P)
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(T); h.flush(); q=subprocess.run([k,'--check',h.name],capture_output=True,text=True); z=subprocess.run([b,'--check',h.name],capture_output=True,text=True) if b else None
    return seed,N,via,q.returncode,q.stderr,bad,(z.returncode,z.stderr.replace('x','x')) if z else None,T
if __name__=='__main__':
    k,n,s=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); b=sys.argv[4] if len(sys.argv)>4 else None; c=collections.Counter()
    with ProcessPoolExecutor(4) as ex:
        for seed,N,via,rc,e,bad,z,T in ex.map(one,[(k,b,s+i) for i in range(n)],chunksize=10):
            key=re.search(r'\[([^\]]+)\]',e); w='33〜' if N>32 else '17〜32' if N>16 else '〜16'
            t='!!! 誤受理' if rc==0 and bad else '受理' if rc==0 else '悪を断る' if bad else '良を断る '+(key[1] if key else str(rc)); c[w,t]+=1
            if t[0]=='!' and c['見せた']<2: c['見せた']+=1; print('!!!',seed,via,T)
            if z and N<=16 and (z[0]!=rc or re.sub(r'/tmp/\w+','',z[1])!=re.sub(r'/tmp/\w+','',e)): c['基準と違う（16以下）']+=1; print('違う',seed,e,z)
            if 'runtime error' in e or 'Sanitizer' in e: c['報告']+=1
    for a in sorted(c.items(),key=str): print(a)
