"""符号付きの和・差・積・割り算と、商を使った積の上限を、乱数の関数で試す。
関数を作り、コンパイラが受理したら、同じ関数をここの実行器で動かして、あふれと0割りが起きないかを見る。
使い方: python3 signfuzz.py newlangc 開始 終了 [比べる版]"""
import random,subprocess,sys,os,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
R={'i8':(-128,127),'u8':(0,255),'i16':(-32768,32767),'u16':(0,65535)}
class Bad(Exception): pass
class Ret(Exception): pass
class Brk(Exception):
    def __init__(s,v): s.v=v
class Far(Exception): pass
def arith(op,a,b,T):
    lo,hi=R[T]
    if op in '/%':
        if b==0: raise Bad
        q=abs(a)//abs(b); q=-q if (a<0)!=(b<0) else q
        r=q if op=='/' else a-q*b
        if op=='/' and not lo<=q<=hi: raise Bad   # 最小値 % -1 は、仕様で0
    else: r=a+b if op=='+' else a-b if op=='-' else a*b
    if not lo<=r<=hi: raise Bad
    return r
CMP={'<':lambda a,b:a<b,'<=':lambda a,b:a<=b,'>':lambda a,b:a>b,'>=':lambda a,b:a>=b,'==':lambda a,b:a==b}
class G:
    def __init__(s,seed):
        s.r=random.Random(seed); s.n=0; s.T=s.r.choice(['i8','i8','i8','u8','u8','i16','u16'])
        s.W={'i8':'i16','u8':'u16'}.get(s.T); s.p=['x','y','z']; s.cells=['p','q'] if s.r.random()<.5 else []
    def name(s): s.n+=1; return f'v{s.n}'
    def const(s,T,small=False):
        lo,hi=R[T]; r=s.r
        c=r.choice([0,1,2,3,5,7,10,11,12,15,16,-1,-2,-3,-10,-11,100,hi,hi-1,lo,lo+1,hi//2,hi//3,r.randint(lo,hi)] if not small else [0,1,1,2,3,-1,10,5])
        return min(max(c,lo),hi)
    def atom(s,env,T):
        c=[v for v,t in env if t==T]
        return ('v',s.r.choice(c)) if c and s.r.random()<.75 else ('c',s.const(T),T)
    def cond(s,env,T): return (s.r.choice(['<','<=','>','>=','<','<=','==']),s.atom(env,T),s.atom(env,T))
    def body(s,env,depth,loop=False):
        env=list(env); out=[]; r=s.r
        for _ in range(r.randint(2,6 if depth==0 else 3)):
            T=s.W if s.W and r.random()<.12 else s.T
            k=r.random()
            if k<.38: out.append(('guard',s.cond(env,T)))
            elif k<.75:
                op=r.choice('++--***/%'); a=s.atom(env,T); b=s.atom(env,T)
                if op=='*' and r.random()<.5:   # x <= a / y の形
                    ds=[o for o in out if o[0]=='let' and o[2][0]=='op' and o[2][1]=='/']
                    if ds: b=ds[-1][2][3]
                n=s.name(); out.append(('let',n,('op',op,a,b,T))); env.append((n,T))
            elif k<.80 and s.W:
                n=s.name(); out.append(('let',n,('wide',s.atom(env,s.T),s.W))); env.append((n,s.W))
            elif k<.88 and depth<2:
                n=s.name(); c=s.cond(env,T); a=s.body(env,depth+1); b=s.body(env,depth+1)
                out.append(('if',n,c,a,b)); env.append((n,s.T))
            elif k<.94 and s.cells:
                if r.random()<.5: n=s.name(); out.append(('read',n,r.choice(s.cells))); env.append((n,s.T))
                else: out.append(r.choice([('store',r.choice(s.cells),s.atom(env,s.T)),('call',r.choice(s.cells),s.atom(env,s.T))]))
            elif depth==0 and s.T!='u16':
                i,a,n=s.name(),s.name(),s.name(); e=env+[(i,s.T),(a,s.T)]
                out.append(('loop',n,i,a,('c',s.const(s.T,True),s.T),s.atom(env,s.T),s.r.choice(['<','>','<=','>=']),s.atom(env,s.T),s.body(e,2),s.r.choice('++-'),s.r.choice([1,1,2,3]),s.r.choice([i,a,None])))
                env.append((n,s.T))
        return out,s.atom(env,s.T)
    def make(s): s.f=s.body([(p,s.T) for p in s.p],0); return s
    def A(s,a): return a[1] if a[0]=='v' else f'{a[2]}({a[1]})'
    def C(s,c): return f'{s.A(c[1])} {c[0]} {s.A(c[2])}'
    def text(s,b,tail=lambda s,x:x):
        o=[]; T=s.T
        for x in b[0]:
            k=x[0]
            if k=='guard': o.append(f'if ({s.C(x[1])}) {{ unit }} else {{ return {T}(0); }};')
            elif k=='let' and x[2][0]=='op': o.append(f'let {x[1]} = {s.A(x[2][2])} {x[2][1]} {s.A(x[2][3])};')
            elif k=='let': o.append(f'let {x[1]} = {x[2][2]}({s.A(x[2][1])});')
            elif k=='if': o.append(f'let {x[1]} = if ({s.C(x[2])}) {{ {s.text(x[3])} }} else {{ {s.text(x[4])} }};')
            elif k=='read': o.append(f'let {x[1]} = read({x[2]});')
            elif k=='store': o.append(f'store({x[1]}, {s.A(x[2])});')
            elif k=='call': o.append(f'put({x[1]}, {s.A(x[2])});')
            else:
                _,n,i,a,i0,a0,c,lim,bd,op,st,res=x
                o.append(f'let {n} = loop ({i} = {s.A(i0)}, {a} = {s.A(a0)}) {{ if ({i} {c} {s.A(lim)}) {{ let {n}b = {{ {s.text(bd)} }}; continue({i} {op} {T}({st}), {n}b); }} else {{ break {res or f"{T}({st})"}; }} }};')
        return ' '.join(o)+' '+s.A(b[1])
    def src(s):
        T=s.T; ps=', '.join([f'{p}: {T}' for p in s.p]+[f'{c}: ref<write, {T}>' for c in s.cells])
        return f'fn put(p: ref<write, {T}>, x: {T}) -> unit {{ store(p, x); unit }}\nfn f({ps}) -> {T} {{ {s.text(s.f)} }}\nfn main() -> unit {{ unit }}\n'
    def run(s,b,e,cells):
        def A(a): return e[a[1]] if a[0]=='v' else a[1]
        def C(c): return CMP[c[0]](A(c[1]),A(c[2]))
        for x in b[0]:
            k=x[0]; s.steps+=1
            if s.steps>4000: raise Far
            if k=='guard':
                if not C(x[1]): raise Ret
            elif k=='let' and x[2][0]=='op': e[x[1]]=arith(x[2][1],A(x[2][2]),A(x[2][3]),x[2][4])
            elif k=='let': e[x[1]]=A(x[2][1])
            elif k=='if': e[x[1]]=s.run(x[3] if C(x[2]) else x[4],dict(e),cells)
            elif k=='read': e[x[1]]=cells[x[2]]
            elif k in('store','call'): cells[x[1]]=A(x[2])
            else:
                _,n,i,a,i0,a0,c,lim,bd,op,st,res=x; I,V=A(i0),A(a0)
                while True:
                    s.steps+=1
                    if s.steps>4000: raise Far
                    e2=dict(e); e2[i]=I; e2[a]=V
                    if CMP[c](I,A(lim)): V2=s.run(bd,e2,cells); I=arith(op,I,st,s.T); V=V2
                    else: e[n]=I if res==i else V if res==a else st; break
        return A(b[1])
    def try_(s,k):
        r=random.Random(k); lo,hi=R[s.T]
        cs=[lo,lo+1,-1,0,1,2,3,10,11,hi-1,hi,hi//2]; cs=[c for c in cs if lo<=c<=hi]
        def lits(o):
            if isinstance(o,tuple) and len(o)==3 and o[0]=='c': cs.extend(v for v in(o[1]-1,o[1],o[1]+1) if lo<=v<=hi)
            elif isinstance(o,(tuple,list)):
                for y in o: lits(y)
        lits(s.f); done=0
        for _ in range(1500):
            v=[r.choice(cs) if r.random()<.7 else r.randint(lo,hi) for _ in range(5)]
            if r.random()<.2: v[1]=v[0]
            s.steps=0
            try: s.run(s.f,dict(zip(s.p,v)),{'p':v[3],'q':v[4]}); done+=1
            except Bad: return 'BAD',v
            except (Ret,Far): pass
        return 'ok',done
if __name__=='__main__':
    exe,lo,hi=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); old=sys.argv[4] if len(sys.argv)>4 else None
    tmp=tempfile.mkdtemp()
    def check(x,f):
        try: q=subprocess.run([x,'--check',f],capture_output=True,text=True,timeout=60)
        except subprocess.TimeoutExpired: return 'timeout',''
        return q.returncode,q.stderr
    def one(k):
        g=G(k).make(); f=f'{tmp}/{k}.nl'; open(f,'w').write(g.src())
        c,e=check(exe,f); o=check(old,f)[0] if old else None; os.remove(f)
        w=g.try_(k)
        return k,c,e,o,w
    n=collections.Counter()
    with ThreadPoolExecutor(3) as ex:
        for k,c,e,o,w in ex.map(one,range(lo,hi)):
            n['受理' if c==0 else '断る' if c in(1,2,3) else f'異常 {c}']+=1
            if c==0:
                if w[0]=='BAD': n['誤受理']+=1; print('!!! 誤受理',k,w[1],flush=True)
                elif w[1]: n['受理して最後まで動いた']+=1
            elif c not in(1,2,3): print('!!!',k,c,flush=True)
            else:
                n['診断 '+(e.split('[')[1].split(']')[0] if '[' in e else '?')]+=1
                if w[0]=='ok': n['動かして壊れないのに断る']+=1
            if old and o==0 and c!=0: n['前は受理']+=1; print('失う受理',k,e.split('\n')[0],flush=True)
            if old and o!=0 and c==0: n['新しく受理']+=1
    print(lo,hi,dict(n))
