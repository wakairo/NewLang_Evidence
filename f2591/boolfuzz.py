"""boolに入れた条件、「両方ではない」、boolを返す関数、boolを運ぶくり返しの乱数。
python3 boolfuzz.py newlangc 本数 種 [基準のnewlangc]
同じ木をPankの文とPythonの両方にし、小さい値と端の値を全部入れて、桁あふれ、引き過ぎ、範囲外、0割りを探す。悪い入力が1つでもあるのに受理したら !!!"""
import sys,random,subprocess,tempfile,collections,itertools
from concurrent.futures import ProcessPoolExecutor
M=2**64-1; P=2**63-1
class Bad(Exception): pass
class Ret(Exception): pass
class Long(Exception): pass
CMP={'<':lambda a,b:a<b,'<=':lambda a,b:a<=b,'>':lambda a,b:a>b,'>=':lambda a,b:a>=b,'==':lambda a,b:a==b,'!=':lambda a,b:a!=b}
class G:
    def __init__(z,seed):
        z.r=random.Random(seed); z.k=0; z.nums=['n','m']; z.bools=['c']; z.helper=None; z.single=z.r.random()<.75   # 4本に3本は、操作を最後の1つだけにする
    def nm(z,c): z.k+=1; return c+str(z.k)
    def term(z):
        q=z.r.random()
        if q<.62: return ('v',z.r.choice(z.nums))
        if q<.82: return ('len',)
        return ('k',z.r.choice([0,0,1,1,2,3]))
    def cmp(z):
        a=('v',z.r.choice(z.nums)); b=z.term()
        while b==a: b=z.term()
        return ('cmp',z.r.choice(['<','<','<=','>','>=','==','!=','==']),a,b)
    def atom(z): return ('b',z.r.choice(z.bools)) if z.r.random()<.6 else z.cmp()
    def cond(z,d=0):
        q=z.r.random()
        if d>1 or q<.4: return z.atom()
        if q<.55: return ('not',('b',z.r.choice(z.bools)))
        return (z.r.choice(['and','or']),z.atom(),z.atom())
    def op(z):
        r=z.r; q=r.random(); v=lambda:('v',r.choice(z.nums))
        if q<.3: return ('sub',v(),z.term())
        if q<.6: return ('elem',v())
        if q<.75: return ('div',v(),v())
        if q<.9: return ('add',v(),('k',1))
        return ('elem2',v(),('k',1))
    def stm(z,d):
        r=z.r; q=r.random()
        if q<.34:
            e=z.cond(); n=z.nm('b'); z.bools.append(n); return ('let',n,e)
        if q<.46:
            e=('if',z.atom(),z.atom() if r.random()<.6 else ('t',True),z.atom() if r.random()<.6 else ('t',False)); n=z.nm('b'); z.bools.append(n); return ('let',n,e)
        if q<.58:
            e=('if',z.atom(),z.term(),z.term()); n=z.nm('x'); z.nums.append(n); return ('let',n,e)
        if q<.72: return ('ret',z.cond())
        if q<.80 and z.helper: 
            e=('call',('v',r.choice(z.nums)),z.term()); n=z.nm('b'); z.bools.append(n); return ('let',n,e)
        if d<2:
            c=z.cond(); s=(list(z.nums),list(z.bools)); a=z.block(d+1,r.randint(0,1)); z.nums,z.bools=list(s[0]),list(s[1]); b=z.block(d+1,0) if r.random()<.3 else []; z.nums,z.bools=s; return ('when',c,a,b)
        return ('do',z.op()) if not z.single else z.stm(d)
    def block(z,d,n,last=False): return [z.stm(d) for _ in range(n)]+([] if z.single and not last else [('do',z.op())])
    def body(z):
        h=z.helper; q=z.k%3
        if q==0: return E(h)
        if q==1 or h[0]!='if': return f'if ({E(h)}) {{ return true; }} else {{ return false; }}' if h[0]!='if' else f'if ({E(h[1])}) {{ return {E(h[2])}; }} else {{ return {E(h[3])}; }}'
        return f'if ({E(h[1])}) {{ return {E(h[2])}; }} else {{ unit }}; {E(h[3])}'
    def loop(z):
        r=z.r; i,b,x,o=z.nm('i'),z.nm('b'),z.nm('x'),z.nm('x'); lim=z.term(); b0=r.choice([('t',False),('t',True),z.cmp()]); x0=z.term(); s=(list(z.nums),list(z.bools))
        z.nums+=[i,x]; z.bools+=[b]
        first=[('do',z.op())] if r.random()<.4 and not z.single else []
        end=[]   # 抜ける所で、運んだboolを確かめてから使う
        if r.random()<.65:
            lim=('len',) if r.random()<.6 else lim; g=('b',b) if r.random()<.8 else z.cond(); end=[('when',g,[('do',r.choice([('elem',('v',x)),('elem',('v',x)),('sub',('v',i),('v',x)),('sub',lim,('v',x)),z.op()]))],[])]
        if r.random()<.5 and not z.single: first=[('when',('b',b),first or [('do',('elem',('v',x)))],[])]
        t0=z.cmp(); nb=r.choice([z.cmp(),('if',t0,('t',True),('b',b)),('if',t0,('t',True),('b',b)),('b',b),('t',True),('if',z.cmp(),('t',True),('b',b))]); nx=r.choice([('if',t0,('v',i),('v',x)),('if',t0,('v',i),('v',x)),('v',x),('v',i),('if',('b',b),('v',x),('v',i)),('if',z.cmp(),('v',i),('v',x))])
        z.nums=s[0]+[o]; z.bools=s[1]
        z.nums.pop(); out=('loop',i,b,x,lim,b0,x0,first,nb,nx,o,end)
        z.nums.append(o); return out
def E(e):   # 木→文
    t=e[0]
    if t=='v' or t=='b': return e[1]
    if t=='len': return 'len(s)'
    if t=='k': return f'usize({e[1]})'
    if t=='t': return 'true' if e[1] else 'false'
    if t=='cmp': return f'{E(e[2])} {e[1]} {E(e[3])}'
    if t=='not': return '!'+E(e[1])
    if t in('and','or'): return f'{E(e[1])} {"&&" if t=="and" else "||"} {E(e[2])}'
    if t=='if': return f'if ({E(e[1])}) {{ {E(e[2])} }} else {{ {E(e[3])} }}'
    if t=='call': return f'g({E(e[1])}, {E(e[2])})'
    if t=='sub': return f'{E(e[1])} - {E(e[2])}'
    if t=='add': return f'{E(e[1])} + {E(e[2])}'
    if t=='div': return f'{E(e[1])} / {E(e[2])}'
    if t=='elem': return f'read(element(s, {E(e[1])}))'
    if t=='elem2': return f'read(element(s, {E(e[1])} - {E(e[2])}))'
C=[0]
def S(b,p='    '):
    o=''
    for s in b:
        t=s[0]
        if t=='let': o+=f'{p}let {s[1]} = {E(s[2])};\n'
        elif t=='ret': o+=f'{p}if ({E(s[1])}) {{ return usize(0); }} else {{ unit }};\n'
        elif t=='when': o+=f'{p}if ({E(s[1])}) {{\n{S(s[2],p+"    ")}{p}    unit\n{p}}} else {{\n{S(s[3],p+"    ")}{p}    unit\n{p}}};\n'
        elif t=='do': C[0]+=1; o+=f'{p}let z{C[0]} = {E(s[1])};\n'
        else:
            _,i,b_,x,lim,b0,x0,first,nb,nx,out,end=s
            o+=f'{p}let {out} = loop ({i} = usize(0), {b_} = {E(b0)}, {x} = {E(x0)}) {{\n{p}    if ({i} >= {E(lim)}) {{\n{S(end,p+"        ")}{p}        break {x};\n{p}    }} else {{ unit }};\n{S(first,p+"    ")}{p}    let nb{i} = {E(nb)};\n{p}    let nx{i} = {E(nx)};\n{p}    continue({i} + usize(1), nb{i}, nx{i});\n{p}}};\n'
    return o
def V(e,w):
    t=e[0]
    if t in('v','b'): return w[e[1]]
    if t=='len': return w['L']
    if t in('k','t'): return e[1]
    if t=='cmp': return CMP[e[1]](V(e[2],w),V(e[3],w))
    if t=='not': return not V(e[1],w)
    if t=='and': return V(e[1],w) and V(e[2],w)
    if t=='or': return V(e[1],w) or V(e[2],w)
    if t=='if': return V(e[2],w) if V(e[1],w) else V(e[3],w)
    if t=='call': return V(w['g'],{'p':V(e[1],w),'q':V(e[2],w)})
    a=V(e[1],w); b=V(e[2],w) if len(e)>2 else 0
    if t=='sub':
        if a<b: raise Bad
        return a-b
    if t=='add':
        if a+b>M: raise Bad
        return a+b
    if t=='div':
        if not b: raise Bad
        return a//b
    if t=='elem2':
        if a<b: raise Bad
        a-=b
    if a>=w['L']: raise Bad
    return 0
def X(b,w):
    for s in b:
        t=s[0]
        if t=='let': w[s[1]]=V(s[2],w)
        elif t=='ret':
            if V(s[1],w): raise Ret
        elif t=='when': X(s[2] if V(s[1],w) else s[3],w)
        elif t=='do': V(s[1],w)
        else:
            _,i,b_,x,lim,b0,x0,first,nb,nx,out,end=s; w[i],w[b_],w[x]=0,V(b0,w),V(x0,w)
            for step in range(12):
                if w[i]>=V(lim,w): X(end,w); w[out]=w[x]; break
                X(first,w); B,N=V(nb,w),V(nx,w); w[i]+=1; w[b_],w[x]=B,N
            else: raise Long
def make(seed):
    z=G(seed); r=z.r
    if r.random()<.35:
        a=('cmp',r.choice(list(CMP)),('v','p'),('v','q')); z.helper=a if r.random()<.5 else ('if',a,r.choice([('t',True),('t',False),('cmp',r.choice(list(CMP)),('v','p'),('k',r.choice([0,1,2])))]),r.choice([('t',True),('t',False),('cmp',r.choice(list(CMP)),('v','q'),('k',r.choice([0,1,2])))]))
    b=[z.stm(0) for _ in range(r.randint(1,3))]
    if r.random()<.45: b.append(z.loop())
    b+=[z.stm(0) for _ in range(r.randint(0,2))]+[('when',z.cond(),z.block(1,0,True),[])]
    t=(f'fn g(p: usize, q: usize) -> bool {{ {z.body()} }}\n' if z.helper else '')+f'fn f(s: span<read,u8>, n: usize, m: usize, c: bool) -> usize {{\n{S(b)}    usize(1)\n}}\nfn main() -> unit {{ unit }}\n'
    return b,z.helper,t
def one(j):
    k,seed,base=j; b,h,t=make(seed); bad=None
    for L in (0,1,2,3,5,P):
        for n in (0,1,2,3,4,5,P,M-1,M):
            for m in (0,1,2,3,5,P,M):
                for c in (False,True):
                    try: X(b,{'n':n,'m':m,'c':c,'L':L,'g':h})
                    except Bad: bad=(L,n,m,c); break
                    except (Ret,Long): pass
                if bad: break
            if bad: break
        if bad: break
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(t); f.flush()
        def run(x):
            try: q=subprocess.run([x,'--check',f.name],capture_output=True,text=True,timeout=60); return q.returncode,q.stderr
            except subprocess.TimeoutExpired: return 9,'[時間]'
        a=run(k); m=run(base) if base else None
    return seed,bad,a,m and m[0]
if __name__=='__main__':
    k,n,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); base=sys.argv[4] if len(sys.argv)>4 else None; c=collections.Counter()
    with ProcessPoolExecutor(4) as ex:
        for s,bad,(rc,e),m in ex.map(one,[(k,seed+i,base) for i in range(n)],chunksize=8):
            if rc==0 and bad: c['!!! 誤受理']+=1; print('!!!',s,bad,'基準',m)
            elif rc==0: c['受理']+=1; c['基準は断る']+=bool(m)
            elif bad: c['悪を断る']+=1
            else:
                y=e[e.find('[')+1:e.find(']')]; c['良を断る '+y]+=1
                if m==0: print('失う',s,y)
                if '-v' in sys.argv and c['良を断る '+y]<3: print(make(s)[2],e[:300])
    print(dict(c))
