# 同じ呼出しを何度もくり返す乱数。関数の中で選び、つなぎ、片付け、途中で戻る。全部の道をPythonで実行して、解放したノードの読取りと引算のあふれを探す。
# HARD=1: 危険な例のうち、道の半分以下だけで起き、同じ呼出しを5回以上くり返すものだけを流す（検出力が高い）。
# 使い方: SEC=秒 python3 rep.py 開始 終了 新compiler 旧compiler
import random,sys,os,time,collections,itertools
from lib import *
import pth
NS='abc'; NONEP="Option<ptr<Node>>::None"
class Bad(Exception): pass
class Stop(Exception): pass
class Ret(Exception):
    def __init__(s,v): s.v=v
SIG="on: bool, up: bool, a: ptr<Node>, b: ptr<Node>, c: ptr<Node>, i: usize, k: usize, mx: usize, s: ref<read,LifetimeDomain>"
ARG="{0}, {1}, {2}, {3}, {4}, {5}, {6}, mx, s"
class G:
    def __init__(g,seed): g.r=random.Random(seed); g.n=0; g.fs=[]
    def nm(g,x='v'): g.n+=1; return f'{x}{g.n}'
    # 文は (text, exec(env,state)) 。env: 名前→値、state: next, freed
    def block(g,ps,ints,bools,depth,rt,infn,size):
        out=[]; ps=list(ps); ints=list(ints); bools=list(bools); r=g.r
        for _ in range(r.randint(1,size)):
            t=r.random(); x,y=r.choice(ps),r.choice(ps)
            if t<.3: out.append((f"link({x}, Option<ptr<Node>>::Some({y}), s);",lambda e,S,x=x,y=y: S.link(e[x],e[y])))
            elif t<.48: out.append((f"link({x}, {NONEP}, s);",lambda e,S,x=x: S.link(e[x],None)))
            elif t<.56:
                w,o=g.nm(),r.choice(bools); out.append((f"let {w} = if ({o}) {{ {x} }} else {{ {y} }};",lambda e,S,w=w,o=o,x=x,y=y: e.__setitem__(w,e[x] if e[o] else e[y]))); ps.append(w)
            elif t<.62:
                w=g.nm()
                out.append((f"match next({x}, s) {{ None => {{ unit }}, Some({w}) => {{ link({w}, {NONEP}, s); unit }}, }};",lambda e,S,x=x: (S.link(S.nx[S.live(e[x])],None) if S.nx[S.live(e[x])] else None)))
            elif t<.78 and depth:
                o=r.choice(bools); A=g.block(ps,ints,bools,depth-1,rt,infn,2); B=g.block(ps,ints,bools,depth-1,rt,infn,2) if r.random()<.5 else []
                if infn and r.random()<.3:
                    v=g.val(rt,ps,ints,bools); A=A+[(f"return {v[0]};",v[2])]; tail='' ; 
                    out.append((f"if ({o}) {{ {' '.join(a for a,_ in A)} }} else {{ {' '.join(a for a,_ in B)} unit }};",lambda e,S,o=o,A=A,B=B: g.ex(A if e[o] else B,e,S)))
                else: out.append((f"if ({o}) {{ {' '.join(a for a,_ in A)} unit }} else {{ {' '.join(a for a,_ in B)} unit }};",lambda e,S,o=o,A=A,B=B: g.ex(A if e[o] else B,e,S)))
            elif t<.84:
                i=r.choice(ints); 
                def f(e,S,i=i):
                    if not e[i]<=e['mx']: raise Stop
                out.append((f"assert({i} <= mx);",f))
            elif t<.9:
                w,o=g.nm(),r.choice(bools); i,j=r.choice(ints),r.choice(ints); out.append((f"let {w} = if ({o}) {{ {i} }} else {{ {j} }};",lambda e,S,w=w,o=o,i=i,j=j: e.__setitem__(w,e[i] if e[o] else e[j]))); ints.append(w)
            elif g.fs:
                l,ex,w,rt2=g.call(r.choice(g.fs),ps,ints,bools); out.append((l,ex)); (ps if rt2=='ptr<Node>' else ints if rt2=='usize' else bools if rt2=='bool' else []).append(w)
        g.last=(ps,ints,bools); return out
    def val(g,rt,ps,ints,bools):
        x=g.r.choice(ps if rt=='ptr<Node>' else ints if rt=='usize' else bools if rt=='bool' else ['unit'])
        def f(e,S): raise Ret(e.get(x))
        return x,None,f
    def call(g,f,ps,ints,bools):
        r=g.r; a=[r.choice(bools),r.choice(bools),r.choice(ps),r.choice(ps),r.choice(ps),r.choice(ints),r.choice(ints)]; w=g.nm()
        def ex(e,S): e[w]=g.run(f,[e[z] for z in a],e['mx'],S)
        return f"let {w} = {f[0]}({ARG.format(*a)});",ex,w,f[1]
    def ex(g,b,e,S):
        for _,f in b: f(e,S)
    def run(g,f,a,mx,S):
        e=dict(zip(['on','up','a','b','c','i','k'],a)); e['mx']=mx
        try: g.ex(f[2],e,S); f[3](e,S)
        except Ret as x: return x.v
    def fn(g):
        rt=g.r.choice(['unit','unit','ptr<Node>','usize','usize','bool']); n=g.nm('f')
        b=g.block('abc',['i','k'],['on','up'],2,rt,True,3); L=g.last
        if g.r.random()<.75:
            for x in 'abc': b.append((f"link({x}, {NONEP}, s);",lambda e,S,x=x: S.link(e[x],None)))
        v=g.val(rt,*L); f=(n,rt,b,v[2]); g.fs.append(f)
        return f"fn {n}({SIG}) -> {rt} {{ {' '.join(a for a,_ in b)} {v[0]} }}\n"
    def build(g):
        r=g.r; psub=r.choice([0,0,.1,.3]); F=''.join(g.fn() for _ in range(r.randint(1,3))); M=[]; ps=list('abc'); ints=['i0','k0']; bools=['pick','pock']
        for _ in range(r.randint(2,4)):
            f=r.choice(g.fs); n=r.choice([1,1,3,6]); g.reps=max(getattr(g,'reps',0),n)
            for _ in range(n):
                l,ex,w,rt=g.call(f,ps,ints,bools); body=l[l.index('=')+2:-1]
                M.append((f"let {w} = loan_read(life) {{ |s| {body} }};\n",ex)); (ps if rt=='ptr<Node>' else ints if rt=='usize' else bools if rt=='bool' else []).append(w)
            if r.random()<.25: i=r.choice(ints); M.append((f"assert({i} <= mx);\n",lambda e,S,i=i: None if e[i]<=e['mx'] else S.stop()))
            if r.random()<psub:
                i=r.choice(ints)
                def sub(e,S,i=i):
                    if e['mx']<e[i]: raise Bad('sub')
                M.append((f"let {g.nm('d')} = mx - {i};\n",sub))
        order=list('abc'); r.shuffle(order)
        for k,x in enumerate(order):
            M.append((end(x),lambda e,S,x=x: S.free(x)))
            if k<2:
                left=[p for p in ps if p in order[k+1:]]+[p for p in ps if p not in 'abc']; y=r.choice(left)
                def rd(e,S,y=y):
                    t=S.nx[S.live(e[y])]
                    if t: S.live(t)
                if r.random()<.8: M.append(("{ "+pth.FOL%y+"unit };\n",rd))
        body="".join(a for a,_ in M)
        pre="let pock = chance(); let c1 = chance(); let c2 = chance(); let c3 = chance();\n"+"".join(f"let {n} = if ({c}) {{ usize(3) }} else {{ usize(99) }};\n" for n,c in (('i0','c1'),('k0','c2'),('mx','c3')))
        src=pth.prog(F,pre+body+"finalize_domain(life)\n",'abc')
        bad=None; g.nbad=0; first=None
        for pk,po,i,k,m in itertools.product((1,0),(1,0),(3,99),(3,99),(3,99)):
            S=State(); e=dict(a='a',b='b',c='c',pick=pk,pock=po,i0=i,k0=k,mx=m)
            try: g.ex(M,e,S)
            except Bad as x: g.nbad+=1; bad=bad or (str(x),pk,po,i,k,m)
            except Stop: pass
        return src,bad
class State:
    def __init__(s): s.nx=dict(a=None,b=None,c=None); s.dead=set()
    def live(s,x):
        if x in s.dead: raise Bad('stale')
        return x
    def link(s,x,y): s.nx[s.live(x)]=y
    def free(s,x): s.dead.add(s.live(x))
    def stop(s): raise Stop
def chk(c,p): r=run([c,'--check',p]); m=re.search(r'\[([\w-]+)\]',r.stderr); return r.returncode,m.group(1) if m else ('' if not r.returncode else r.stderr[:60])
HARD=os.environ.get('HARD'); T0=time.time(); LIM=float(os.environ.get('SEC','45')); W=os.environ.get('RD','/tmp/w/r')
def j(s):
    if time.time()-T0>LIM: return s,'skip','',''
    g=G(s); src,bad=g.build()
    if HARD and not(bad and g.nbad<=16 and g.reps>=5): return s,'easy','',''
    p=f'{W}/q{os.getpid()}.nl'; open(p,'w').write(src); n=chk(sys.argv[3],p); o=('','')
    if n[0]==0: o=chk(sys.argv[4],p)
    os.remove(p); return s,bad[0] if bad else 'good','OK' if n[0]==0 else ('CRASH ' if n[0]!=3 else '')+n[1],('new:'+o[1] if o[0] else 'both') if n[0]==0 else ''
if __name__=='__main__':
    with cf.ProcessPoolExecutor(int(os.environ.get('J','4'))) as ex: R=list(ex.map(j,range(int(sys.argv[1]),int(sys.argv[2])),chunksize=8))
    print(round(time.time()-T0),'s')
    for k,v in collections.Counter(x[1:] for x in R).most_common(): print(v,*k)
    print('FALSEACCEPT',[x[0] for x in R if x[1] in('stale','sub') and x[2]=='OK'][:10],'CRASH',[x[0] for x in R if x[2].startswith('CRASH')][:5])
