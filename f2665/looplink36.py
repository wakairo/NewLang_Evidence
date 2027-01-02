#!/usr/bin/env python3
"""くり返しの中でlinkを置き、次の周や後でたどる（くり返しの仮定を「候補のどれか」に緩めた所、順3の control.c）。正解は c と回数 n を全部動かして付ける。
usage: looplink36.py 種 本数 基準 候補…｜show 種　　周は i < n（n は1〜3の u8、0〜3は c で決まる）。持ち運ぶ ptr（t）も、次の周へ替える"""
import random,subprocess,sys,collections
from concurrent.futures import ThreadPoolExecutor
N='xyz'
def gen(s):
    r=random.Random(s); V=['x','y','z','t']
    def op(d=0):
        k=r.random()
        if k<.34 and d<2:
            v=r.choice(V); return ('chk',v,[op(d+1) for _ in range(r.randint(1,3))],r.choice([v,v,r.choice(V),r.choice(['n'+u for u in V])]))      # v.k < 4 を見た後、何かして、番号に使う
        if k<.55: return ('set',r.choice(V),r.choice(V+['nx','ny','nz','nt','None']),r.random()<.6)     # a.next = b | b.next の写し | None。最後は関数で置くか
        if k<.78: return ('put',r.choice(['n'+v for v in V]+V),r.choice([1,2,9]),r.random()<.6)      # a または a.next の先の k を書く
        if k<.81: return ('use',r.choice(V+['n'+v for v in V]))                                        # k を番号に使う
        if d<2: return ('if',r.choice(['c','i','!c']),[op(d+1) for _ in range(r.randint(1,2))],[op(d+1) for _ in range(r.randint(0,1))])
        return ('use',r.choice(V))
    return dict(init=[r.choice([None,'x','y','z']) for _ in N],body=[op() for _ in range(r.randint(1,4))],carry=r.choice(['t','t','x','y','z','nt','ny']),brk=r.random()<.2,fn=r.random()<.5,n=r.choice([1,2,3]),start=r.choice(N),end=r.choice(['x','y','z']))
def sim(P,c):
    K=dict.fromkeys(N,1); L=dict(zip(N,P['init'])); t=P['start']
    class Bad(Exception): pass
    def at(v):
        if v=='t': return t
        if v[0]=='n': return L[at(v[1])]
        return v
    def use(v):
        q=at(v)
        if q and K[q]>3: raise Bad
    def run(B,i):
        for o in B:
            if o[0]=='set': L[at(o[1])]=None if o[2]=='None' else at(o[2])
            elif o[0]=='put':
                q=at(o[1])
                if q: K[q]=o[2]
            elif o[0]=='use': use(o[1])
            elif o[0]=='chk':
                if K[at(o[1])]<4: run(o[2],i); use(o[3])
            else: run(o[2] if {'c':c,'!c':not c,'i':i==0}[o[1]] else o[3],i)
    try:
        for i in range(P['n'] if c or not P.get('zero') else 0):
            run(P['body'],i)
            if P['brk'] and c: break
            q=at(P['carry']); t=q or t
        run(P.get('after',[]),9)
    except Bad: return True
    return False
def text(P):
    cnt=[0]
    def R(m,v,f): return f'{{ let w = ref_from_ptr({m}, {v}, d); {f} }}'
    def load(v): return R('read',v,'read(w@next)')
    def name(v): return v
    def on(v,f,none='unit'):
        if v[0]!='n': return f(v)
        cnt[0]+=1; b=f'q{cnt[0]}'; return f'match {load(v[1])} {{ None => {{ {none} }}, Some({b}) => {{ {f(b)} }}, }}'
    def B(ops): return ' '.join(one(o)+';' for o in ops)+' unit'
    def one(o):
        if o[0]=='set':
            a=o[1]; b='Option<ptr<N>>::None' if o[2]=='None' else load(o[2][1]) if o[2][0]=='n' else f'Option<ptr<N>>::Some({o[2]})'
            if o[3]: return f'{{ let b = {b}; set({a}, b, d) }}'
            return f'{{ let b = {b}; {R("write",a,"store(w@next, b)")} }}'
        if o[0]=='put': return on(o[1],lambda q:f'put({q}, u8({o[2]}), d)' if o[3] else R('write',q,f'store(w@k, u8({o[2]}))'))
        if o[0]=='use': return on(o[1],lambda q:f'use(get({q}, d))' if 0 else f'{{ let k = {R("read",q,"read(w@k)")}; let tb = Array<u8,4>{{u8(1), u8(2), u8(3), u8(4)}}; let g = loan_read(tb) {{ |j| read(element(array_span(j), usize(k))) }}; unit }}')
        if o[0]=='chk': return f'if ({R("read",o[1],"read(w@k)")} < u8(4)) {{ {" ".join(one(x)+";" for x in o[2])} {one(("use",o[3]))}; unit }} else {{ unit }}'
        c={'c':'c','!c':'!c','i':'i == u8(0)'}[o[1]]; return f'if ({c}) {{ {B(o[2])} }} else {{ {B(o[3])} }}'
    nxt=on(P['carry'],lambda q:q,'t') if P['carry'][0]=='n' else P['carry']
    go='let m = '+nxt+'; continue(i + u8(1), m);'
    if P['brk']: go=f'if (c) {{ break unit; }} else {{ unit }}; '+go
    body=f'{{ let d = d0; unit }}' if 0 else ''
    w=' '.join(f'set({v}, Option<ptr<N>>::Some({P["init"][j]}), d);' for j,v in enumerate(N) if P['init'][j])
    lp=('let m = if (c) { u8(%d) } else { u8(0) }; '%P['n'] if P.get('zero') else '')+f'loop (i = u8(0), t = {P["start"]}) {{ if (i < {"m" if P.get("zero") else "u8(%d)"%P["n"]}) {{ {" ".join(one(o)+";" for o in P["body"])} {go} }} else {{ break unit; }} }}; {" ".join(one(o)+";" for o in P.get("after",[]))} unit'
    s='struct N { k: u8, next: Option<ptr<N>> }\nfn set(a: ptr<N>, b: Option<ptr<N>>, d: ref<read,LifetimeDomain>) -> unit { let w = ref_from_ptr(write, a, d); store(w@next, b) }\nfn put(a: ptr<N>, v: u8, d: ref<read,LifetimeDomain>) -> unit { let w = ref_from_ptr(write, a, d); store(w@k, v) }\n'
    if P['fn']: s+=f'fn work(x: ptr<N>, y: ptr<N>, z: ptr<N>, c: bool, d: ref<read,LifetimeDomain>) -> unit {{ {lp} }}\n'
    inner='loan_read(dm) { |d| '+w+(' work(x, y, z, c, d)' if P['fn'] else ' '+lp)+' };'
    def alloc(v,done,rest): return f'match try_allocate_one<N>() {{ None => {{ {"".join(free(u) for u in done)} finalize_domain(dm); u8(0) }}, Some(b{v}) => {{ let OneBacking {{ allocation: a{v}, raw: w{v} }} = b{v}; let i{v} = into_slot<N>(w{v}); let {v} = loan_read(dm) {{ |s| initialize(i{v}, N {{ k: u8(1), next: Option<ptr<N>>::None }}, s) }}; {rest} }}, }}'
    def free(v): return f'let e{v} = loan_exclusive_read(dm) {{ |w| destroy({v}, w) }}; deallocate(a{v}, erase_slot<N>(e{v})); '
    t=alloc('x','',alloc('y','x',alloc('z','xy',inner+' '+''.join(map(free,N))+'finalize_domain(dm); u8(1)')))
    return s+f'export(c) fn go(c: bool) -> u8 {{ let dm = lifetime_domain(); {t} }}\nfn main() -> unit {{ unit }}\n'
def one(s):
    P=gen(s); t=text(P); bad=sim(P,0) or sim(P,1); R=[]
    for v in V:
        try: q=subprocess.run([v,'--check','/dev/stdin'],input=t,capture_output=True,text=True,timeout=20); R.append('受理' if not q.returncode else (q.stderr.split('[')+['?'])[1].split(']')[0])
        except subprocess.TimeoutExpired: R.append('時間')
    return s,bad,R
if __name__=='__main__':
    if sys.argv[1]=='show': print(text(gen(int(sys.argv[2])))); sys.exit()
    V=sys.argv[3:]; a=int(sys.argv[1])
    with ThreadPoolExecutor(4) as e: X=list(e.map(one,range(a,a+int(sys.argv[2]))))
    print(len(X),'悪',sum(x[1] for x in X))
    for i,v in enumerate(V):
        W=[x[0] for x in X if x[1] and x[2][i]=='受理']; l=[x[0] for x in X if not x[1] and x[2][0]=='受理'!=x[2][i]]; g=[x[0] for x in X if not x[1] and x[2][0]!='受理'==x[2][i]]
        print(v,'!!! 誤受理',len(W),W[:5],'失う良',len(l),l[:5],'新しい良',len(g),g[:3],collections.Counter((('悪' if x[1] else '良'),x[2][i]) for x in X).most_common(8))
