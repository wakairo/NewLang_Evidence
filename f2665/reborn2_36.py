"""受け取った場所を終えて作り直す関数（#2596 の 02ab526a）。Domain を2つ受け取り、どちらの下で終え、どちらの下に作り直し、どちらで使うかを混ぜる。
腕、両方の腕、くり返し、早い return、別の関数、前の ptr、値も混ぜる。正解は、条件の2通りをまねて動かして付ける。
usage: reborn2_36.py 種 本数 newlangc…      reborn2_36.py show 種"""
import sys,random,subprocess,re,collections
from concurrent.futures import ThreadPoolExecutor
class Bad(Exception): pass
H='''struct N { k: u8 }
struct T { r: ptr<N>, a: Allocation, d1: LifetimeDomain, d2: LifetimeDomain }
fn hw(r: ptr<N>, s: ref<read,LifetimeDomain>, v: u8) -> unit { let w = ref_from_ptr(write, r, s); store(w@k, v) }
'''
for x in(1,2):
    for y in(1,2): H+=f'fn m{x}{y}(o: T, v: u8) -> T {{ let T {{ r, a, d1, d2 }} = o; let e = loan_exclusive_read(d{x}) {{ |w| destroy(r, w) }}; let n = loan_read(d{y}) {{ |s| initialize(e, N {{ k: v }}, s) }}; T {{ r: n, a: a, d1: d1, d2: d2 }} }}\n'
def gen(R):
    good=R.random()<.6; g=[R.choice((1,2))]; cur={g[0]}; ops=[]
    def dom(): return next(iter(cur)) if len(cur)==1 and (good or R.random()<.7) else R.choice((1,2))
    for _ in range(R.randint(1,5)):
        k=R.choice(['read','write','hw','re','re','ifre','ifre','if2','loop','ret','ifret','call','callif','old','ifw','lpre'])
        if k=='old' and R.random()<.7: k='re'
        x=dom(); y=R.choice((1,2)); z=R.choice((1,2)) if R.random()<.4 else y; v=R.choice((0,1,2,3,9)); u=R.choice((0,3,9))
        if k in('ifre','callif','ifret') and R.random()<.5: y=x
        if k=='loop' and R.random()<.7: y=x
        ops.append((k,x,y,z,v,u))
        if k in('re','call'): cur={y}
        elif k in('ifre','callif'): cur=cur|{y}
        elif k=='if2': cur={y,z}
        elif k=='loop': cur={y}
    return g[0],ops,R.choice((0,0,0,1)),(dom() if R.random()<.9 else R.choice((1,2)))
def text(c):
    g,ops,swap,z=c; b=''; r='r'; old=None; n=0; D=['','d1','d2']; A_=['a']; known=False
    def end(r,x,n): return f'let e{n} = loan_exclusive_read({D[x]}) {{ |w| destroy({r}, w) }}; '
    def mk(y,v,n): return f'loan_read({D[y]}) {{ |s| initialize(e{n}, N {{ k: u8({v}) }}, s) }}'
    w=lambda r,x,v:f'loan_read({D[x]}) {{ |s| let w = ref_from_ptr(write, {r}, s); store(w@k, u8({v})) }}'
    idx='{ let t = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_read(t) { |q| read(element(array_span(q), usize(%s))) } }'
    rd=lambda r,x,n,ix=True:f'let v{n} = loan_read({D[x]}) {{ |s| let w = ref_from_ptr(read, {r}, s); read(w@k) }}; '+(f'let i{n} = '+idx%f'v{n}'+'; ' if ix else '')
    R_=lambda r:f'T {{ r: {r}, a: {A_[0]}, d1: {D[1]}, d2: {D[2]} }}'
    def out(n,e):
        nonlocal r; t=f'let o{n} = {e}; let T {{ r: r{n}, a: a{n}, d1: da{n}, d2: db{n} }} = o{n}; '; r=f'r{n}'; A_[0]=f'a{n}'; D[1]=f'da{n}'; D[2]=f'db{n}'; return t
    arm=lambda x,y,v,n:f'{{ {end(r,x,n)}let y{n} = {mk(y,v,n)}; {R_(f"y{n}")} }}'
    def re_(x,y,v,n): return f'{{ {end(r,x,n)}{mk(y,v,n)} }}'
    for k,x,y,zz,v,u in ops:
        n+=1; q=f'r{n}'; prev=r; kn=known; known=known or k in('write','hw','re','if2','loop','call')
        if k=='read': b+=rd(r,x,n,kn)
        elif k=='write': b+=w(r,x,v)+'; '
        elif k=='ifw': b+=f'if (c) {{ {w(r,x,v)} }} else {{ unit }}; '
        elif k=='hw': b+=f'loan_read({D[x]}) {{ |s| hw({r}, s, u8({v})) }}; '
        elif k=='re': b+=f'let {q} = {re_(x,y,v,n)}; '; r=q; old=prev
        elif k=='ifre': b+=out(n,f'if (c) {arm(x,y,v,n)} else {{ {R_(r)} }}'); old=prev
        elif k=='if2': b+=out(n,f'if (c) {arm(x,y,v,n)} else {arm(x,zz,u,n)}'); old=prev
        elif k=='loop': # 2回まわる。2回目は y の下で終えないといけない
            e_=f'loop (j = u8(0), h = {R_(r)}) {{ if (j < u8(2)) {{ let T {{ r: hr, a: ha, d1: h1, d2: h2 }} = h; let e{n} = loan_exclusive_read(h{x}) {{ |w| destroy(hr, w) }}; let hn = loan_read(h{y}) {{ |s| initialize(e{n}, N {{ k: u8({v}) }}, s) }}; continue(j + u8(1), T {{ r: hn, a: ha, d1: h1, d2: h2 }}); }} else {{ break h; }} }}'; b+=out(n,e_); old=prev
        elif k=='lpre': b+=out(n,f'loop (j = u8(0)) {{ if (c) {{ break {arm(x,y,v,n)}; }} else {{ break {R_(r)}; }} }}'); old=prev
        elif k=='ret': b+=f'if (c) {{ return {R_(r)}; }} else {{ unit }}; '
        elif k=='ifret': b+=f'if (c) {{ {end(r,x,n)}let y{n} = {mk(y,v,n)}; return {R_(f"y{n}")}; }} else {{ unit }}; '
        elif k in('call','callif'):
            c_=f'm{x}{y}({R_(r)}, u8({v}))'; b+=out(n,c_ if k=='call' else f'if (c) {{ {c_} }} else {{ {R_(r)} }}'); old=prev
        elif k=='old': b+=rd(old or r,x,n,False)
    F=f'fn f(r: ptr<N>, a: Allocation, d1: LifetimeDomain, d2: LifetimeDomain, c: bool) -> T {{ {b}T {{ r: {r}, a: {A_[0]}, d1: {D[1+swap]}, d2: {D[2-swap]} }} }}\n'; D=['','d1','d2']
    G=f'''export(c) fn go(c: bool) -> u8 {{ match try_allocate_one<N>() {{ None => {{ u8(0) }}, Some(g) => {{ let OneBacking {{ allocation: a0, raw }} = g; let e1 = lifetime_domain(); let e2 = lifetime_domain(); let i = into_slot<N>(raw); let p = loan_read(e{g}) {{ |s| initialize(i, N {{ k: u8(1) }}, s) }};
 let o = f(p, a0, e1, e2, c); let T {{ r, a, d1, d2 }} = o; {rd("r",z,0)}let e = loan_exclusive_read(d{z}) {{ |w| destroy(r, w) }}; deallocate(a, erase_slot<N>(e)); finalize_domain(d1); finalize_domain(d2); i0 }}, }} }}\nfn main() -> unit {{ unit }}\n'''
    return H+F+G
def bad(c):
    g,ops,swap,z=c
    for C in(0,1):
        try:
            gov,val,gen_,known=g,1,0,False; oldg=None; done=False
            def need(x):
                if gov!=x: raise Bad
            sw=swap
            for k,x,y,zz,v,u in ops:
                pg=gen_; kn=known; known=known or k in('write','hw','re','if2','loop','call')
                if k in('read','old'):
                    need(x)
                    if k=='old' and oldg is not None and oldg!=gen_: raise Bad
                    if val>3 and kn and k=='read': raise Bad
                elif k in('write','hw') or k=='ifw' and C: need(x); val=v
                elif k in('re','call') or k in('ifre','callif','lpre') and C: need(x); gov,val=y,v; gen_+=1
                elif k=='if2': need(x); gov,val=(y,v) if C else (zz,u); gen_+=1
                elif k=='loop': need(x); gov=y; need(x); val=v; gen_+=2
                elif k=='ret' and C: sw=0; break
                elif k=='ifret' and C: need(x); gov,val=y,v; sw=0; break
                if k in('re','ifre','if2','loop','lpre','call','callif'): oldg=pg
            if sw: gov=3-gov
            need(z)
            if val>3: raise Bad
        except Bad: return True
    return False
import os
ONE=os.environ.get('ONE')   # ONE=1：Domain を1つだけにする（腕の合流やくり返しが通る形。誤りは値と前の ptr だけ）
if ONE:
    g0,t0=gen,text
    def gen(R):
        g,ops,sw,z=g0(R); return 1,[(k,1,1,1,v,u) for k,x,y,zz,v,u in ops],0,1
    def text(c):
        t=re.sub(r'fn m(12|21|22)\(.*\n','',t0(c)); t=re.sub(r', d2: LifetimeDomain','',t); t=re.sub(r', d2: \w+','',t); t=re.sub(r', d2 \}',' }',t); t=re.sub(r'd1: h1, d2: h2','d1: h1',t)
        return t.replace('let e2 = lifetime_domain(); ','').replace('f(p, a0, e1, e2, c)','f(p, a0, e1, c)').replace('finalize_domain(d2); ','')
def prog(i): return text(gen(random.Random(i)))
if __name__=='__main__':
    if sys.argv[1]=='show': c=gen(random.Random(int(sys.argv[2]))); print('悪' if bad(c) else '良',c); print(text(c)); sys.exit()
    S,N=int(sys.argv[1]),int(sys.argv[2]); X=[(S+i,gen(random.Random(S+i))) for i in range(N)]; X=[(i,bad(c),text(c)) for i,c in X]; base=None; print(N,'本、悪',sum(b for _,b,_ in X))
    def one(K,s): q=subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1]
    for K in sys.argv[3:]:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:one(K,x[2]),X))
        print(K,collections.Counter(('悪' if x[1] else '良',m or '受理') for x,(r,m) in zip(X,R)).most_common(14)); print('  !!! 誤受理',[x[0] for x,(r,m) in zip(X,R) if r==0 and x[1]][:12])
        if base: print('  失う良',[x[0] for x,u,w in zip(X,base,R) if u[0]==0 and w[0] and not x[1]][:8],'新しい良',sum(u[0]!=0 and w[0]==0 and not x[1] for x,u,w in zip(X,base,R)))
        base=base or R
        ex={}; [ex.setdefault(m,x[0]) for x,(r,m) in zip(X,R) if r and not x[1]]; print('  断る良の例',ex)
