# Cを呼ぶ形（#2531）の乱数の反例。手元の配列2つ、積、localを、Cの関数・Pankの関数・別名のspan・腕・くり返しで読み書きし、添字に使う。
# 本体を作ると同時に解釈器で動かし（Cが書く値と返す値は乱数）、範囲の外に出る添字を全部見つける。それを全部 if で守った版（正しい）と、1つだけ守らない版（誤り）を対にして流す。
#   python3 crand.py 開始 終了 newlangc…    誤りの版が受理されたら !!!
import sys,random,collections,os
from ccall import D,chk
DD=D+'''fn hz(d: span<write,usize>) -> unit { wz(d) }
fn hc(d: span<write,usize>, c: bool) -> unit { if (c) { wz(d); return unit; } else { unit }; unit }
fn h1(d: ref<write,usize>) -> unit { w1(d) }
fn hr(d: span<write,usize>) -> usize { rz(d) }
fn hm(d: span<write,usize>, s: span<read,usize>) -> unit { mv(d, s) }
fn hR(q: ref<write,R>) -> unit { w1(q@b) }
fn hs(d: span<write,usize>, v: usize) -> unit { if (usize(0) < len(d)) { store(element(d, usize(0)), v) } else { unit } }
fn hw(d: span<write,usize>) -> usize { wz(d); num() }
fn hl(d: span<write,usize>) -> unit { loop (i = usize(0)) { if (i < len(d)) { w1(element(d, i)); continue(i + usize(1)); } else { break unit; } } }
'''
class Trap(Exception): pass
class Brk(Exception): pass
W=[0,1,2,3,5,9]
class M:   # one run
    def __init__(s,r,seen=None): s.seen=set() if seen is None else seen; s.r=r; s.mem={'a':[0,1,2],'e':[2,0,1],'q':[0,1],'t':[1]}; s.c=r.random()<.5
# spans: name -> (array, start, length). values: ('k',n) ('v',name) ; index uses are numbered
class G:
    def __init__(s,r): s.r=r; s.n=0; s.uses=0
    def nv(s,p='v'): s.n+=1; return f'{p}{s.n}'
    def val(s,V): return ('v',s.r.choice(V)) if V and s.r.random()<.6 else ('k',s.r.choice([0,0,1,1,2,2,3]))
    def span(s,S): return s.r.choice(list(S))
    def sub(s,S):
        n=s.span(S); a,b,l=S[n]
        if s.r.random()<.4 or l==0: return (n,None),(a,b,l)
        i=s.r.randrange(l); k=s.r.randint(1,l-i); return (n,(i,k)),(a,b+i,k)
    def idx(s,V,l=3): v=s.val(V); return v if v[0]=='v' or v[1]<l else ('k',0)
    def use(s): s.uses+=1; return s.uses
    def stmts(s,V,S,d,n):
        r=s.r; V=list(V); S=dict(S); o=[]
        for _ in range(n):
            z=r.random()
            if z<.22: v=s.nv(); x=s.span(S); o.append(('get',v,x,S[x],s.idx(V,S[x][2]),s.use())); V.append(v)
            elif z<.27: v=s.nv(); f=r.choice([0,1]); o.append(('getf',v,f)); V.append(v)
            elif z<.31: v=s.nv(); o.append(('gett',v)); V.append(v)
            elif z<.36: v=s.nv(); o.append(('num',v)); V.append(v)
            elif z<.43: x=s.span(S); o.append(('put',x,S[x],s.idx(V,S[x][2]),s.val(V),s.use()))
            elif z<.63: q,m=s.sub(S); o.append(('cw',r.choice(['wz','wz','hz','hc','wo','hs','hl','hw']),q,m,s.val(V)))
            elif z<.67: x=s.span(S); o.append(('cw1',r.choice(['w1','h1']),x,S[x],s.idx(V,S[x][2]),s.use()))
            elif z<.70: o.append(('cf',r.choice(['a','b','hR'])))
            elif z<.72: o.append(('ct',))
            elif z<.76: q,m=s.sub(S); o.append(('cr',r.choice(['rz','hr']),q,m))
            elif z<.80: o.append(('mv',r.choice(['mv','hm']),*s.sub(S),*s.sub(S)))
            elif z<.84: q,m=s.sub(S); x=s.nv('z'); o.append(('let',x,q)); S[x]=m
            elif z<.93 and d: o.append(('if',r.choice(['c','yes','lt','eq']),s.val(V),s.val(V),s.stmts(V,S,d-1,r.randint(0,3)),s.stmts(V,S,d-1,r.randint(0,2))))
            elif d: i=s.nv('i'); p=s.nv('p'); out=s.nv(); k=s.r.choice([1,2]); W2=V+[i,p]; b=s.stmts(W2,S,d-1,r.randint(1,4)); o.append(('loop',i,p,s.val(V),k,b,s.val(W2+[x[1] for x in b if x[0] in('get','getf','gett','num')]),out)); V.append(out)
            else: l=r.choice([2,3,3]); o.append(('see',s.idx(V,l),l,s.use()))
        if r.random()<.7: l=r.choice([2,3,3]); o.append(('see',s.idx(V,l),l,s.use()))
        return o
def T(v): return f'usize({v[1]})' if v[0]=='k' else v[1]
def Q(q): return q[0] if q[1] is None else f'subspan({q[0]}, usize({q[1][0]}), usize({q[1][1]}))'
def show(B,g):   # g: guarded uses
    o=''
    for x in B:
        k=x[0]
        def ix(sp,v,u,f,els='unit'): e=f'element({sp}, {T(v)})'; return f'if ({T(v)} < len({sp})) {{ {f(e)} }} else {{ {els} }}' if u in g else f(e)
        if k=='get': o+=f'let {x[1]} = {ix(x[2],x[4],x[5],lambda e:f"read({e})","usize(0)")}; '
        elif k=='getf': o+=f'let {x[1]} = read(r@{"ab"[x[2]]}); '
        elif k=='gett': o+=f'let {x[1]} = read(t); '
        elif k=='num': o+=f'let {x[1]} = num(); '
        elif k=='put': o+=ix(x[1],x[3],x[5],lambda e:f'store({e}, {T(x[4])})')+'; '
        elif k=='cw': o+={'wo':f'wo(Option<span<write,usize>>::Some({Q(x[2])}))','hc':f'hc({Q(x[2])}, c)','hs':f'hs({Q(x[2])}, {T(x[4])})','hw':f'see(hw({Q(x[2])}))'}.get(x[1],f'{x[1]}({Q(x[2])})')+'; '
        elif k=='cw1': o+=ix(x[2],x[4],x[5],lambda e:f'{x[1]}({e})')+'; '
        elif k=='cf': o+='hR(r); ' if x[1]=='hR' else f'w1(r@{x[1]}); '
        elif k=='ct': o+='w1(t); '
        elif k=='cr': o+=f'see({x[1]}({Q(x[2])})); '
        elif k=='mv': o+=f'{x[1]}({Q(x[2])}, {Q(x[4])}); '
        elif k=='let': o+=f'let {x[1]} = {Q(x[2])}; '
        elif k=='see': o+=(f'if ({T(x[1])} < len(y{x[2]})) {{ see(read(element(y{x[2]}, {T(x[1])}))) }} else {{ unit }}; ' if x[3] in g else f'see(read(element(y{x[2]}, {T(x[1])}))); ')
        elif k=='if': o+=f'if ({dict(c="c",yes="yes()",lt=T(x[2])+" < "+T(x[3]),eq=T(x[2])+" == "+T(x[3]))[x[1]]}) {{ {show(x[4],g)}unit }} else {{ {show(x[5],g)}unit }}; '
        else: o+=f'let {x[7]} = loop ({x[1]} = usize(0), {x[2]} = {T(x[3])}) {{ {show(x[5],g)}if ({x[1]} < usize({x[4]})) {{ continue({x[1]} + usize(1), {T(x[6])}); }} else {{ break {T(x[6])}; }} }}; '
    return o
def run(B,m,E,bad,g):   # out of range: records the use; guarded: skips, or gives 0
    E=dict(E); r=m.r; ev=lambda v:v[1] if v[0]=='k' else E[v[1]]
    def at(p,v,u):
        m.seen.add(u)
        if v<p[2]: return p[1]+v
        if u in g: return None
        bad.add(u); raise Trap
    def wr(p,vals=None):
        for i in range(p[2]): m.mem[p[0]][p[1]+i]=r.choice(W) if r.random()<.8 else m.mem[p[0]][p[1]+i]
    for x in B:
        k=x[0]
        if k=='get': i=at(x[3],ev(x[4]),x[5]); E[x[1]]=0 if i is None else m.mem[x[3][0]][i]
        elif k=='getf': E[x[1]]=m.mem['q'][x[2]]
        elif k=='gett': E[x[1]]=m.mem['t'][0]
        elif k=='num': E[x[1]]=r.choice(W)
        elif k=='put':
            i=at(x[2],ev(x[3]),x[5])
            if i is not None: m.mem[x[2][0]][i]=ev(x[4])
        elif k=='cw':
            if x[1]=='hs': m.mem[x[3][0]][x[3][1]]=ev(x[4])
            elif x[1]!='hc' or m.c: wr(x[3])
        elif k=='cw1':
            i=at(x[3],ev(x[4]),x[5])
            if i is not None: m.mem[x[3][0]][i]=r.choice(W)
        elif k=='cf': m.mem['q'][0 if x[1]=='a' else 1]=r.choice(W)
        elif k=='ct': m.mem['t'][0]=r.choice(W)
        elif k=='mv':
            p,q=x[3],x[5]
            if p[0]==q[0] and p[1]<q[1]+q[2] and q[1]<p[1]+p[2]: raise Trap
            wr(p)
        elif k=='see':
            m.seen.add(x[3])
            if ev(x[1])>=x[2] and x[3] not in g: bad.add(x[3]); raise Trap
        elif k=='if': c={'c':m.c,'yes':r.random()<.5,'lt':ev(x[2])<ev(x[3]),'eq':ev(x[2])==ev(x[3])}[x[1]]; run(x[4] if c else x[5],m,E,bad,g)
        elif k=='loop':
            p=ev(x[3])
            for i in range(x[4]+1):
                E[x[1]]=i; E[x[2]]=p; Z=run(x[5],m,E,bad,g); p=x[6][1] if x[6][0]=='k' else Z[x[6][1]]
            E[x[7]]=p
    return E
def flat(B):
    for x in B:
        yield x
        if x[0]=='if': yield from flat(x[4]); yield from flat(x[5])
        if x[0]=='loop': yield from flat(x[5])
def make(seed):
    r=random.Random(seed); g=G(r); B=g.stmts([],{'x':('a',0,3),'e':('e',0,3)},2,r.randint(3,9)); G_=set()
    seen=set(); q=random.Random(seed+2)
    for _ in range(60):
        try: run(B,M(q,seen),{},set(),set(range(1,g.uses+1)))
        except Trap: pass
    G_=set(range(1,g.uses+1))-seen   # a use that no run reaches is guarded
    while 1:   # find every use that can go out of range
        bad=set(); q=random.Random(seed)
        for _ in range(60):
            try: run(B,M(q),{},bad,G_)
            except Trap: pass
        if not bad: break
        G_|=bad
    P=lambda gs: DD+f'fn f(n: usize, c: bool) -> unit {{ let a = Array<usize,3>{{usize(0), usize(1), usize(2)}}; let e0 = Array<usize,3>{{usize(2), usize(0), usize(1)}}; let b = Array<usize,3>{{usize(0), usize(0), usize(0)}}; let b2 = Array<usize,2>{{usize(0), usize(0)}}; let q = R {{ a: usize(0), b: usize(1) }}; let t0 = usize(1); loan_write(a) {{ |xr| loan_write(e0) {{ |er| loan_read(b) {{ |yr| loan_read(b2) {{ |zr| loan_write(q) {{ |r| loan_write(t0) {{ |t| let x = array_span(xr); let e = array_span(er); let y3 = array_span(yr); let y2 = array_span(zr); {show(B,gs)}unit }} }} }} }} }} }} }}\nfn main() -> unit {{ unit }}\n'
    L=sorted(G_); h=[]
    for u in L:   # one use not guarded: keep only those that a run reaches
        bad=set(); q=random.Random(seed+1)
        for _ in range(60):
            try: run(B,M(q),{},bad,G_-{u})
            except Trap: pass
        if u in bad: h.append((u,P(G_-{u})))
    return P(G_),h
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); K=sys.argv[3:]; c={k:collections.Counter() for k in K}
    for i in range(a,b):
        ok,H=make(i); H=H if len(H)<4 else random.Random(i).sample(H,3)
        for k in K:
            q=chk(k,ok); c[k]['good '+q]+=1
            if q=='CRASH': print('!!! CRASH',i)
            if q!='OK' and os.environ.get('PRINT'): print(' x ',i,q,ok[len(DD):])
            for u,t in H:
                z=chk(k,t); c[k]['bad '+('OK' if z=='OK' else 'refused, pair '+('ok' if q=='OK' else 'refused'))]+=1
                if z in('OK','CRASH'): print('!!!',k,i,u,z,t[len(DD):])
    for k in K: print(a,b,k,dict(c[k]))
