import random,subprocess as sp,sys,os,concurrent.futures as cf
BIN=sys.argv[1]; BASE=sys.argv[2]; N0=int(sys.argv[3]); N=int(sys.argv[4]); D=sys.argv[5]; NAT=len(sys.argv)>6
os.makedirs(D,exist_ok=True)
class Bad(Exception): pass
class Ret(Exception):
    def __init__(s,v): s.v=v
TY={'u8':(0,255),'i8':(-128,127),'u16':(0,65535),'usize':(0,2**64-1),'i32':(-2**31,2**31-1),'i64':(-2**63,2**63-1)}
class Gen:
    def __init__(g,seed):
        g.r=random.Random(seed); g.T=g.r.choice(['u8','u8','i8','i8','u16','usize','i32','i64']); g.lo,g.hi=TY[g.T]; g.n=0; g.fns=[]
    def lit(g):
        r=g.r; k=r.random()
        small=[0,1,1,1,2,3,4,5,9,10]
        if g.lo<0 and k<.3: v=-r.choice(small[1:])
        elif k<.9: v=r.choice(small)
        else: v=r.choice([g.lo,g.hi,g.hi-1,g.hi//2])
        return ('lit',v)
    def new(g): g.n+=1; return 'v%d'%g.n
    def vars(g,env,t): return [k for k,(u,m) in env.items() if u==t]
    def atom(g,env):
        c=[('var',v) for v in g.vars(env,'i')]+[('fld',v,f) for v in g.vars(env,'P') for f in 'ab']
        if c and g.r.random()<.75: return g.r.choice(c[-4:] if g.r.random()<.6 else c)
        return g.lit()
    def cond(g,env):
        k=g.r.random(); bs=g.vars(env,'b')
        if bs and k<.2: return ('var',g.r.choice(bs))
        op=g.r.choice(['<','<','<','==','<=']); a,b=g.atom(env),g.lit()
        if g.r.random()<.25: a,b=b,a
        if k>.93: b=g.atom(env)
        return ('cmp',op,a,b)
    def arith(g,env):
        op=g.r.choice(['+','+','-','*','/','/','%']); a,b=g.atom(env),g.lit()
        if op in '/%' and g.r.random()<.8 or g.r.random()<.3: a,b=b,a
        if g.r.random()<.15: b=g.atom(env)
        return ('bin',op,a,b)
    def expr(g,env,t,d):
        r=g.r; k=r.random()
        if t=='i':
            if d<=0: return g.atom(env) if k<.6 else g.arith(env)
            if k<.12: return g.atom(env)
            if k<.32: return g.arith(env)
            if k<.40:
                vs=[v for v in g.vars(env,'i') if env[v][1]]
                if vs: return ('read',r.choice(vs))
        else:
            vs=g.vars(env,t)
            if vs and k<.35: return ('var',r.choice(vs))
            if d<=0 or k<.5:
                if t=='S':
                    m=r.random()
                    return ('S','A',None) if m<.25 else ('S','B',g.atom(env)) if m<.7 else ('S','C',('P',g.atom(env),g.atom(env)))
                return ('P',g.atom(env),g.atom(env))
        k=r.random()
        if t=='i' and k<.25 and g.vars(env,'i'):
            v=('var',r.choice(g.vars(env,'i'))); b=r.choice([3,5,9,10])
            if r.random()<.3: return ('if',('cmp','==',v,('lit',0)),([],('lit',r.choice([1,2,-1 if g.lo<0 else 3]))),([],v))
            return ('if',('cmp','<',v,('lit',b)),([],v) if g.lo==0 or r.random()<.5 else ([],('if',('cmp','<',('lit',-b),v),([],v),([],('lit',-1)))),([],('lit',r.choice([b,1,2]))))
        if k<.45: return ('if',g.cond(env),g.block(env,t,d-1),g.block(env,t,d-1))
        if k<.75 and g.vars(env,'S'): return g.match(env,t,d)
        fs=[f for f in g.fns if f[3]==t]
        if fs:
            f=r.choice(fs); return ('call',f[0],[g.arg(env,u) for _,u in f[1]])
        return ('if',g.cond(env),g.block(env,t,d-1),g.block(env,t,d-1))
    def arg(g,env,t):
        if t=='i': return g.atom(env)
        vs=g.vars(env,t)
        if vs and g.r.random()<.7: return ('var',g.r.choice(vs))
        if t=='b': return ('b',g.r.random()<.5)
        return g.expr(env,t,0)
    def match(g,env,t,d):
        s=g.r.choice(g.vars(env,'S')); b,c=g.new(),g.new()
        return ('match',s,g.block(env,t,d-1),b,g.block({**env,b:('i',0)},t,d-1),c,g.block({**env,c:('P',0)},t,d-1))
    def stmts(g,env,n,d):
        out=[]; r=g.r
        for _ in range(n):
            k=r.random()
            if k<.5:
                t=r.choice(['i','i','i','S','P']); v=g.new(); e=g.expr(env,t,d)
                if e[0]=='if' and r.random()<.2:
                    e=('ifret',e[1],e[2],g.expr(env,g.rt,0),r.random()<.5)
                out.append(('let',v,e)); env[v]=(t,1)
            elif k<.62: out.append(('assert',g.cond(env)))
            elif k<.9:
                w=g.write(env,d)
                if w: out.append(w)
            else:
                ws=[g.write(env,0) for _ in range(2)]
                out.append(('sif',g.cond(env),ws[0],ws[1]))
        return out
    def write(g,env,d):
        r=g.r; m=[(k,u) for k,(u,q) in env.items() if q and u!='b']
        if not m: return None
        k,u=r.choice(m)
        if u=='i': return ('w',k,g.atom(env)) if r.random()<.7 else ('cw',k,g.atom(env))
        if u=='P': return ('wf',k,r.choice('ab'),g.atom(env))
        if r.random()<.5: return ('w',k,g.expr(env,'S',0))
        return ('ws',k,g.atom(env))
    def block(g,env,t,d):
        env={k:(u,m) for k,(u,m) in env.items()}
        s=g.stmts(env,g.r.choice([0,0,0,1,1,2]),d-1)
        return (s,g.expr(env,t,d))
    def fn(g,name,ps,t,n,d):
        env={p:(u,0) for p,u in ps}; g.rt=t
        s=g.stmts(env,n,d); b=(s,g.expr(env,t,d)); g.fns.append((name,ps,b,t))
    def make(g):
        r=g.r
        for i in range(r.choice([0,1,1,2])):
            t=r.choice(['i','i','S','P']); ps=[('x','i')]+([('s','S')] if r.random()<.3 else [])+([('p','P')] if r.random()<.3 else [])
            g.fn('g%d'%i,ps,t,r.choice([0,0,1]),r.choice([0,1,1]))
        ps=[('x','i')]+r.sample([('y','i'),('c','b'),('s','S'),('p','P')],r.choice([0,1,2]))
        g.fn('f',ps,'i',r.choice([1,2,2,3,4]),2)
        # end with a consumer
    # print
    def L(g,v): return '%s(%d)'%(g.T,v)
    def E(g,e):
        k=e[0]
        if k=='lit': return g.L(e[1])
        if k=='b': return 'true' if e[1] else 'false'
        if k=='var': return e[1]
        if k=='fld': return e[1]+'@'+e[2]
        if k in('cmp','bin'): return '%s %s %s'%(g.E(e[2]),e[1],g.E(e[3]))
        if k=='read': return 'loan_read(%s) { |r| read(r) }'%e[1]
        if k=='S': return 'S::A' if e[1]=='A' else 'S::%s(%s)'%(e[1],g.E(e[2]))
        if k=='P': return 'P { a: %s, b: %s }'%(g.E(e[1]),g.E(e[2]))
        if k=='if': return 'if (%s) { %s } else { %s }'%(g.E(e[1]),g.B(e[2]),g.B(e[3]))
        if k=='ifret':
            a,b='{ %s }'%g.B(e[2]),'{ return %s; }'%g.E(e[3])
            return 'if (%s) %s else %s'%(g.E(e[1]),*((a,b) if e[4] else (b,a)))
        if k=='call': return '%s(%s)'%(e[1],', '.join(map(g.E,e[2])))
        if k=='match': return 'match %s { A => { %s }, B(%s) => { %s }, C(%s) => { %s } }'%(e[1],g.B(e[2]),e[3],g.B(e[4]),e[5],g.B(e[6]))
        raise Exception(e)
    def W(g,s):
        k=s[0] if s else None
        if k=='w': return 'loan_write(%s) { |r| store(r, %s) }'%(s[1],g.E(s[2]))
        if k=='cw': return 'loan_write(%s) { |r| wr(r, %s) }'%(s[1],g.E(s[2]))
        if k=='wf': return 'loan_write(%s@%s) { |r| store(r, %s) }'%(s[1],s[2],g.E(s[3]))
        if k=='ws': return 'loan_write(%s) { |r| match r { A => { unit }, B(q) => { store(q, %s) }, C(q) => { unit } } }'%(s[1],g.E(s[2]))
        return 'unit'
    def B(g,b): return ''.join(g.St(s)+' ' for s in b[0])+g.E(b[1])
    def St(g,s):
        if s[0]=='let': return 'let %s = %s;'%(s[1],g.E(s[2]))
        if s[0]=='assert': return 'assert(%s);'%g.E(s[1])
        if s[0]=='sif': return 'if (%s) { %s } else { %s };'%(g.E(s[1]),g.W(s[2]),g.W(s[3]))
        return g.W(s)+';'
    def src(g,main):
        T=g.T; o='struct P { a: %s, b: %s }\nsum S { A, B(%s), C(P) }\nfn wr(r: ref<write, %s>, x: %s) -> unit { store(r, x) }\n'%(T,T,T,T,T)
        n={'i':T,'b':'bool','S':'S','P':'P'}
        for f,ps,b,t in g.fns: o+='fn %s(%s) -> %s { %s }\n'%(f,', '.join('%s: %s'%(p,n[u]) for p,u in ps),n[t],g.B(b))
        return o+'fn main() -> unit { %sunit }\n'%main
    # interpret
    def ck(g,v):
        if not g.lo<=v<=g.hi: raise Bad('range')
        return v
    def ev(g,e,env):
        k=e[0]
        if k in('lit','b'): return e[1]
        if k in('var','read'): return env[e[1]]
        if k=='fld': return env[e[1]]['ab'.index(e[2])]
        if k=='cmp':
            a,b=g.ev(e[2],env),g.ev(e[3],env); return a<b if e[1]=='<' else a==b if e[1]=='==' else a<=b
        if k=='bin':
            a,b=g.ev(e[2],env),g.ev(e[3],env); o=e[1]
            if o in '+-*': return g.ck(a+b if o=='+' else a-b if o=='-' else a*b)
            if b==0: raise Bad('div0')
            q=abs(a)//abs(b); q=q if (a<0)==(b<0) else -q; o=='/' and g.ck(q)
            return q if o=='/' else a-q*b
        if k=='S': return ('A',) if e[1]=='A' else (e[1],g.ev(e[2],env))
        if k=='P': return (g.ev(e[1],env),g.ev(e[2],env))
        if k=='if': return g.bl(e[2] if g.ev(e[1],env) else e[3],env)
        if k=='ifret':
            if g.ev(e[1],env)==e[4]: return g.bl(e[2],env)
            raise Ret(g.ev(e[3],env))
        if k=='call': return g.call(e[1],[g.ev(a,env) for a in e[2]])
        if k=='match':
            v=env[e[1]]
            if v[0]=='A': return g.bl(e[2],env)
            i=3 if v[0]=='B' else 5
            env[e[i]]=v[1]; return g.bl(e[i+1],env)
    def wx(g,s,env):
        if not s: return
        k=s[0]
        if k in('w','cw'): env[s[1]]=g.ev(s[2],env)
        elif k=='wf': v=g.ev(s[3],env); p=env[s[1]]; env[s[1]]=(v,p[1]) if s[2]=='a' else (p[0],v)
        elif k=='ws' and env[s[1]][0]=='B': env[s[1]]=('B',g.ev(s[2],env))
    def bl(g,b,env):
        for s in b[0]:
            if s[0]=='let': env[s[1]]=g.ev(s[2],env)
            elif s[0]=='assert':
                if not g.ev(s[1],env): raise Bad('assert')
            elif s[0]=='sif': g.wx(s[2] if g.ev(s[1],env) else s[3],env)
            else: g.wx(s,env)
        return g.ev(b[1],env)
    def call(g,n,a):
        f=[f for f in g.fns if f[0]==n][0]
        try: return g.bl(f[2],dict(zip([p for p,_ in f[1]],a)))
        except Ret as r: return r.v
    def vals(g): return sorted({v for v in [g.lo,g.lo+1,-9,-4,-3,-2,-1,0,1,2,3,4,5,7,8,9,10,11,g.hi//2,g.hi-9,g.hi-4,g.hi-1,g.hi] if g.lo<=v<=g.hi})
    def inputs(g,rnd,n):
        vs=g.vals(); f=g.fns[-1]
        def one(u):
            if u=='i': return rnd.choice(vs)
            if u=='b': return rnd.random()<.5
            if u=='P': return (rnd.choice(vs),rnd.choice(vs))
            k=rnd.choice('ABC'); return ('A',) if k=='A' else ('B',rnd.choice(vs)) if k=='B' else ('C',(rnd.choice(vs),rnd.choice(vs)))
        if len(f[1])==1: return [(v,) for v in vs]
        return [tuple(one(u) for _,u in f[1]) for _ in range(n)]
    def V(g,u,v):
        if u=='i': return g.L(v)
        if u=='b': return 'true' if v else 'false'
        if u=='P': return 'P { a: %s, b: %s }'%(g.L(v[0]),g.L(v[1]))
        return 'S::A' if v[0]=='A' else 'S::B(%s)'%g.L(v[1]) if v[0]=='B' else 'S::C(%s)'%g.V('P',v[1])
def run(*a): return sp.run(a,capture_output=True,text=True)
def one(seed):
    g=Gen(seed); g.make(); p='%s/%d'%(D,seed); open(p+'.nl','w').write(g.src('')); r=run(BIN,'--check',p+'.nl')
    out=[]; code=''
    if r.returncode not in(0,3): out.append('CRASH')
    if r.returncode:
        code=(r.stderr.split('[')+['?]'])[1].split(']')[0] if '[' in r.stderr else r.stderr[:60]
        if run(BASE,'--check',p+'.nl').returncode==0: out.append('REGRESSED '+code)
        if seed%4==0 and 'PRECISION' in code or 'NONZERO' in code:
            rnd=random.Random(seed+1); m=''.join('let q%d = f(%s); '%(i,', '.join(g.V(u,x) for (_,u),x in zip(g.fns[-1][1],a))) for i,a in enumerate(g.inputs(rnd,4)[:4]))
            open(p+'m.nl','w').write(g.src(m))
            if run(BIN,'--check',p+'m.nl').returncode==0: out.append('CALLONLY '+code)
            else: os.remove(p+'m.nl')
        if not out: os.remove(p+'.nl')
        return seed,0,0,out,code
    new=run(BASE,'--check',p+'.nl').returncode!=0
    rnd=random.Random(seed+1); good=[]
    for a in g.inputs(rnd,400):
        try: good.append((a,g.call('f',a)))
        except Bad as b:
            if str(b)!='assert': out.append('UNSOUND %s %s'%(b,a)); break
    rnd.shuffle(good); m=''
    for i,(a,v) in enumerate(good[:6]):
        m+='let q%d = f(%s); assert(q%d == %s); '%(i,', '.join(g.V(u,x) for (_,u),x in zip(g.fns[-1][1],a)),i,g.L(v))
    open(p+'m.nl','w').write(g.src(m)); r=run(BIN,'--check',p+'m.nl')
    if r.returncode: out.append(('PERCALL ' if new or run(BASE,'--check',p+'m.nl').returncode==0 else 'percall-old ')+r.stderr[:160].split('error')[-1])
    else:
        r=run(BIN,p+'m.nl')
        if r.returncode: out.append('C17REJECT '+('new ' if new else 'baseaccepts ' if run(BASE,p+'m.nl').returncode==0 else 'old ')+r.stderr[:160].split('error')[-1])
        elif NAT and (new or seed%10==0):
            open(p+'.c','w').write(r.stdout)
            for o in('-O0','-O2'):
                q=run('gcc-13','-std=c17','-Wall','-Wextra','-pedantic-errors','-Werror','-fsanitize=undefined',o,p+'.c','-o',p+'.x')
                if q.returncode: out.append('CC '+q.stderr[:200]); break
                if run(p+'.x').returncode: out.append('RUN'+o)
            for e in('.c','.x'):
                if os.path.exists(p+e): os.remove(p+e)
    if not out: os.remove(p+'.nl'); os.remove(p+'m.nl')
    return seed,1,int(new),out,code
from collections import Counter
ac=nw=0; C=Counter(); K=Counter(); shown=Counter()
with cf.ProcessPoolExecutor(4) as ex:
    for s,a,n,o,c in ex.map(one,range(N0,N0+N),chunksize=20):
        ac+=a; nw+=n; K[c]+=1
        for x in o:
            k=x.split(' ')[0]; C[k]+=1; shown[k]+=1
            if shown[k]<=4: print(s,x[:230],flush=True)
print('accepted',ac,'newly',nw,dict(C)); print(K.most_common(12))
