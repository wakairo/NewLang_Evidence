#!/usr/bin/env python3
"""advised.py NEWLANGC SEED PROGRAMS [-v] -- is the program that one gets by following the compiler's advice still the same program? (#2701)
A random function of two numbers, a ref to a number and a ref to an array, whose operations lack grounds. Its meaning is computed here, left to right, by a small interpreter that knows nothing of the compiler. The advice (`let part = ...; assert(...);` before the statement, or a block in the place of the operation) is put in as its words say, until the program is accepted; it is then run on 100 pairs of numbers, and the answer and all the memory afterwards are compared.
  other      the program ends with another answer, or other memory: a wrong advice
  late       it ends where the original has no meaning (an operation out of range)
  stops      it stops where the original ends (an assert that runs too early or asks too much; `(or a wider bound` says so itself and is counted apart)
  refused    an advice that cannot be put in, or is not accepted: what the compiler says next
  no C       accepted, and no C"""
import collections,os,random,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
class Out(Exception): pass
class Ret(Exception): pass
HEAD='''unchecked extern(c) fn tick(x: u8) -> u8;
struct Pair { p: u8, q: u8 }
fn bump(w: ref<write,u8>, v: u8) -> u8 { store(w, v); v }
fn two(x: u8, y: u8) -> u8 { x / u8(2) + y / u8(2) }
fn three(x: u8, y: u8, z: u8) -> u8 { x / u8(3) + y / u8(3) + z / u8(3) }
'''
def rng(v):
    if not 0<=v<=255: raise Out
    return v
# an expression is (text, meaning); a region between ⟦ and ⟧ is an operation that may lack a ground; two spaces start a statement
class Gen:
    def __init__(g,r): g.r=r; g.k=0; g.names=['a','b']
    def leaf(g):
        r=g.r; c=r.randrange(8) if not g.dense or r.random()<.3 else 3
        if c<3: x=r.choice(g.names); return x,lambda e:e[x]
        if c<5: return 'read(n)',lambda e:e['N'][0]
        if c<7: i=r.randrange(4); return f'read(element(array_span(z), usize({i})))',lambda e:e['Z'][i]
        v=r.choice([1,2,3,50,200]); return f'u8({v})',lambda e:v
    def expr(g,d):
        r=g.r
        if d<=0: return g.leaf()
        c=r.randrange(15) if not g.dense or r.random()<.3 else r.choice([3,3,8,10,10,11,14,14])
        if c<2: return g.leaf()
        if c<7:
            o=r.choice('+++--*/'); (x,X),(y,Y)=g.expr(d-1),g.expr(d-1)
            if r.random()<.3: v=r.choice([1,2,9]); y,Y=f'u8({v})',lambda e:v
            if x.startswith('u8(') and y.startswith('u8('): x,X='a',lambda e:e['a']
            def f(e):
                p,q=X(e),Y(e)
                if o=='/' and q==0: raise Out
                return rng({'+':p+q,'-':p-q,'*':p*q}[o]) if o!='/' else p//q
            w=lambda t:'{   '+t+' }' if t.startswith('⟦') else t
            return f'⟦{w(x)} {o} {w(y)}⟧',f
        if c<9:
            x,X=g.expr(d-1); 
            def f(e):
                i=X(e)
                if i>3: raise Out
                return e['Z'][i]
            return f'⟦read(element(array_span(z), usize({x})))⟧',f
        if c<11:
            x,X=g.expr(d-1); i=-1 if g.dense and r.random()<.7 else r.randrange(-1,4); t='n' if i<0 else f'element(array_span(z), usize({i}))'
            def f(e): v=X(e); (e['N'] if i<0 else e['Z'])[max(i,0)]=v; return v
            return f'bump({t}, {x})',f
        if c<12:
            x,X=g.expr(d-1)
            def f(e): v=X(e); e['T']+=1; return (v^e['T'])&255
            return f'tick({x})',f
        if c<13 and g.ret:
            x,X=g.expr(d-1); v=r.choice(g.names); k=r.choice([20,100,200])
            def f(e):
                if e[v]>k: raise Ret(7)
                return X(e)
            return f'{{   if ({v} > u8({k})) {{   return u8(7); }} else {{ unit }};   {x} }}',f
        m=r.choice([2,2,3]); S=[g.expr(d-1) for _ in range(m)]
        def f(e): return sum(v//m for v in [s[1](e) for s in S])
        return f"{'two' if m==2 else 'three'}({', '.join(s[0] for s in S)})",f
    def cond(g,d):
        r=g.r; x,X=g.expr(d); k=r.choice([1,8,90]); t=f'{x} > u8({k})'; f=lambda e:X(e)>k
        if r.random()<.5:
            y,Y=g.expr(d); j=r.choice([1,8,90]); o=r.choice(['&&','||']); t=f'{t} {o} {y} > u8({j})'; f0=f; f=(lambda e:f0(e) and Y(e)>j) if o=='&&' else (lambda e:f0(e) or Y(e)>j)
        return t,f
    def name(g): g.k+=1; return f'v{g.k}'
    def body(g,m,d):   # statements, then a value
        r=g.r; T=[]; F=[]; had=g.names[:]
        for _ in range(m):
            c=r.randrange(7)
            if c<2: x,X=g.expr(d); v=g.name(); T.append(f'let {v} = {x};'); F.append(lambda e,v=v,X=X:e.__setitem__(v,X(e))); g.names.append(v)
            elif c<3: x,X=g.expr(d); T.append(f'store(n, {x});'); F.append(lambda e,X=X:e['N'].__setitem__(0,X(e)))
            elif c<4:
                (x,X),(y,Y)=g.expr(d-1),g.expr(d-1)
                def f(e,X=X,Y=Y):
                    i=X(e)
                    if i>3: raise Out   # the element is made before the value is computed
                    v=Y(e)
                    e['Z'][i]=v
                T.append(f'⟦store(element(array_span(z), usize({x})), {y})⟧;'); F.append(f)
            elif c<5:
                t,C=g.cond(d-1); (x,X),(y,Y)=g.body(r.randrange(2),d-1),g.body(r.randrange(2),d-1); v=g.name(); T.append(f'let {v} = if ({t}) {{ {x} }} else {{ {y} }};'); F.append(lambda e,v=v,C=C,X=X,Y=Y:e.__setitem__(v,X(e) if C(e) else Y(e))); g.names.append(v)
            elif c<6:
                (x,X),(y,Y)=g.expr(d),g.expr(d-1); p,q=g.name(),g.name(); T.append(f'let Pair {{ p: {p}, q: {q} }} = Pair {{ p: {x}, q: {y} }};')
                def f(e,p=p,q=q,X=X,Y=Y): i=X(e); j=Y(e); e[p]=i; e[q]=j
                F.append(f); g.names+=[p,q]
            else:
                i,m2,v=g.name(),g.name(),g.name(); (x,X)=g.expr(d-1); g.names+=[i,m2]; (y,Y)=g.expr(d); g.names=g.names[:-2]
                T.append(f'let {v} = loop ({i} = u8(0), {m2} = {x}) {{   if ({i} < u8(3)) {{   continue({i} + u8(1), {y}); }} else {{   break {m2}; }} }};')
                def f(e,i=i,m2=m2,v=v,X=X,Y=Y):
                    w=X(e)
                    for k in range(3): e[i]=k; e[m2]=w; w=Y(e)
                    e[v]=w
                F.append(f); g.names.append(v)
        x,X=g.expr(d); g.names=had
        def run(e):
            for f in F: f(e)
            return X(e)
        return ''.join('  '+t for t in T)+'  '+x,run
def build(seed):
    r=random.Random(f'advised {seed}'); g=Gen(r); g.ret=r.random()<.4; g.dense=r.random()<.6; t,f=g.body(r.choice([0,1,1,2]),r.choice([1,2,2,3])); return 'fn f(n: ref<write,u8>, z: ref<write,Array<u8,4>>, a: u8, b: u8) -> u8 {'+t+' }\n',f
TAIL='''export(c) fn go(a: u8, b: u8, k: u8) -> u8 { let n = b / u8(3); let z = Array<u8,4>{u8(1), a, u8(3), b}; let v = loan_write(n) { |w| loan_write(z) { |y| f(w, y, a, b) } }; if (k < u8(1)) { v } else { if (k < u8(2)) { n } else { if (k < u8(6)) { loan_read(z) { |q| read(element(array_span(q), usize(k - u8(2)))) } } else { u8(0) } } } }
'''
plain=lambda t:t.replace('⟦','').replace('⟧','')
def where(t,o):   # offset in the plain text -> offset in t
    k=0
    for i,c in enumerate(t):
        if c in '⟦⟧': continue
        if k==o: return i
        k+=1
def region(t,i):
    S=[]
    for k,c in enumerate(t[:i+1]):
        if c=='⟦': S.append(k)
        if c=='⟧': S.pop()
    if not S: return None
    d=0
    for k in range(S[-1],len(t)):
        d+=(t[k]=='⟦')-(t[k]=='⟧')
        if d==0: return S[-1],k+1
def statement(t,i):
    S=[None]; k=0
    while k<i:
        if t[k]=='{': S.append(None)
        elif t[k]=='}': S.pop()
        elif t[k:k+2]=='  ': S[-1]=k+2
        k+=1
    return next(x for x in reversed(S) if x is not None)
sq=lambda s:re.sub(r'\s+','',plain(s))
def find(t,lo,hi,x):   # pieces of t[lo:hi] whose plain text is x, standing as a whole operand
    x=sq(x); R=[]; i=lo
    while i<hi:
        if t[i] not in ' ⟧' and not (t[i-1].isalnum() or t[i-1]=='_'):
            j=i; k=0
            while j<hi and k<len(x):
                if t[j] in '⟦⟧' or t[j].isspace(): j+=1; continue
                if t[j]!=x[k]: break
                j+=1; k+=1
            if k==len(x) and not (x[-1].isalnum() and j<hi and t[j].isalnum()):
                while t[i:j].count('⟦')>t[i:j].count('⟧') and j<hi and t[j]=='⟧': j+=1
                if t[i:j].count('⟦')==t[i:j].count('⟧'): R.append((i,j)); i=j; continue
        i+=1
    return R
def lets(s):   # let partK = X; at depth 0
    R=[]
    for m in re.finditer(r'let (part\d*) = ',s):
        d=0; k=m.end()
        while k<len(s) and not (s[k]==';' and d==0): d+=(s[k] in '{(')-(s[k] in '})'); k+=1
        R.append((m[1],s[m.end():k],m.start(),k+1))
    return R
def follow(t,err,n):
    m=re.search(r'a\.nl:(\d+):(\d+)-',err); L=int(m[1])-1; o=int(m[2])-1; h=HEAD.count('\n')
    if L!=h: return None,'not in the function: '+err[:160]
    w=re.search(r'write (before this statement|in the place of (this[^:]*)): (.*)',err)
    if not w: return None,'no advice: '+re.sub(r'a\.nl:\S* ','',err.split('\n')[0])[:100]
    i=where(t,o); R=region(t,i); wide='wider bound' in w[3]; a=w[3]
    if R is None: return None,'the place is no operation of this file'
    if w[2] and w[2].strip()=='this operation' and t.startswith('element(',i):   # the element alone, not the read around it
        d=0
        for k in range(i,len(t)):
            d+=(t[k]=='(')-(t[k]==')')
            if t[k]==')' and d==0: break
        R=(i,k+1)
    u=lambda s:re.sub(r'\bpart(\d*)\b',lambda m:f'part{m[1]}_{n}',s)
    w0=err.split('\n')[0]; old=t[R[0]:R[1]]; P=[]   # the operands, with their marks
    got=lets(a); used=0
    for nm,x,_,_ in got:
        f=[y for y in find(t,R[0]+1,R[1]-1,x)]
        if not f: return None,'an operand that is not there: '+x[:80]
        P.append((nm,x,f))
    if w[1]=='before this statement':
        a=re.split(r' and use the new name| \(or a wider',a)[0]; new=old; ed=[]
        al=[y for nm,x,f in P for y in f]; taken=set(); el='element' in w0 or 'span' in w0
        for nm,x,f in P:   # operands only: what stands inside another operand, or in the value to store, is not one
            same=sum(1 for q in P if sq(q[1])==sq(x)); g=[y for y in f if y not in taken and not any(z!=y and z[0]<=y[0] and y[1]<=z[1] for z in al)]; g=g[:1] if same>1 or el else g
            for y in g: taken.add(y); ed.append((y,u(nm)))
        keep=u(a)
        for nm,x,f in P: keep=keep.replace('= '+x+';','= '+t[f[0][0]:f[0][1]]+';',1)
        t2=t
        for (p,q),nm in sorted(ed,reverse=True): t2=t2[:p]+nm+t2[q:]
        s=statement(t,i); keep=re.sub(r'; (?=let|assert)',';  ',keep.strip()); keep+='' if keep.endswith(';') else ';'
        return t2[:s]+keep+'  '+t2[s:],wide
    a=re.sub(r' \(or a wider.*','',a).strip(); b=a
    for nm,x,f in reversed(P):
        q=next(z for z in lets(b) if z[0]==nm); b=b[:q[2]]+f'let {nm} = '+t[f[0][0]:f[0][1]]+';'+b[q[3]:]
    b=u(b); b=re.sub(r'; (?=let|assert)',';  ',b); b=re.sub(r'^\{ ','{   ',b); z=b.rindex('}'); b=b[:z]+b[z:]
    k=max(m.end() for m in re.finditer(r'assert\([^;]*\);',b)); b=b[:k]+'  ⟦'+b[k:z].strip()+'⟧ '+b[z:]
    if os.environ.get('SPOIL')=='1':   # the same advice, put before the statement: is this file able to see it?
        s=statement(t,i); pre=b[1:k].strip(); return t[:s]+pre+'  '+t[s:R[0]]+b[k:b.rindex('}')].strip()+t[R[1]:],wide
    return t[:R[0]]+b+t[R[1]:],wide
PTS=[0,1,2,3,7,19,49,101,180,255]
MAIN='''#include <stdio.h>
#include <signal.h>
#include <setjmp.h>
#include "l.h"
static sigjmp_buf j; static unsigned T; uint8_t tick(uint8_t x){T++;return (uint8_t)(x^T);} static void h(int s){siglongjmp(j,1);}
int main(void){static const int P[]={0,1,2,3,7,19,49,101,180,255};signal(SIGABRT,h);signal(SIGILL,h);signal(SIGTRAP,h);if(!freopen("/dev/null","w",stderr))return 9;
for(volatile int a=0;a<10;a++)for(volatile int b=0;b<10;b++){for(volatile int k=0;k<6;k++){T=0;if(!sigsetjmp(j,1))printf("%d ",go(P[a],P[b],k));else{printf("X ");break;}}puts("");}return 0;}
'''
def sh(*c,d=None): return subprocess.run(list(map(str,c)),cwd=d,capture_output=True,text=True,timeout=300)
def one(seed):
    t,f=build(seed); first=t; B=[]; n=collections.Counter(programs=1); wide=False; blocks=0
    with tempfile.TemporaryDirectory() as d:
        for step in range(14):
            open(d+'/a.nl','w').write(HEAD+plain(t)+TAIL); q=sh(K,'--check','a.nl',d=d)
            if q.returncode==0: break
            if q.returncode!=3: return seed,first,t,[('check',q.returncode,q.stderr[:150])],n
            r,x=follow(t,q.stderr,step)
            if r is None: n['not followed to the end']+=1; return seed,first,t,[('refused',re.sub(r'\d+','N',x))],n
            n['advices followed']+=1; blocks+=r.count('{')>t.count('{'); wide|=x; t=r
        else: n['not followed to the end']+=1; return seed,first,t,[('refused','14 advices do not do')],n
        n['accepted']+=1; n['accepted at once']+=step==0; n['with a block']+=blocks>0
        open(d+'/x.h','w').write('#include <stdint.h>\nuint8_t tick(uint8_t x);\n'); q=sh(K,'--emit-c-library','l','a.nl','--c-header','x.h',d=d)
        if q.returncode: return seed,first,t,[('no C',q.stderr[:200])],n
        open(d+'/m.c','w').write(MAIN); q=sh('sh','-c','gcc -std=gnu17 -O1 -w m.c l*.c -o m && ./m',d=d)
        if q.returncode: return seed,first,t,[('not run',q.stderr[:200])],n
        O=[x.split() for x in q.stdout.splitlines()]
    i=0
    for a in PTS:
        for b in PTS:
            e=dict(a=a,b=b,N=[b//3],Z=[1,a,3,b],T=0)
            try: v=f(e)
            except Ret as x: v=x.args[0]
            except Out: v=None
            g=O[i]; i+=1; n['runs']+=1
            if v is None:
                if 'X' not in g: B.append(('late',))
                else: n['runs that stop, rightly']+=1
            elif 'X' in g: B.append(('stops, and said so',) if wide else ('stops',))
            elif g!=[str(x) for x in [v,*e['N'],*e['Z']]]: B.append(('other',))
            else: n['runs with the same answer']+=1
    return seed,first,t,sorted(set(B)),n
if __name__=='__main__':
    K=os.path.abspath(sys.argv[1]); s,m=map(int,sys.argv[2:4]); X=list(ThreadPoolExecutor(4).map(one,range(s,s+m))); N=collections.Counter(); [N.update(x[4]) for x in X]; print(dict(N)); C=collections.Counter(); ex={}
    for seed,a,t,B,_ in X:
        for b in B:
            k=' | '.join(map(str,b)); C[k]+=1
            if k not in ex or len(a)<len(ex[k][1]): ex[k]=(seed,a,t)
    for k,v in C.most_common(40): print(v,k,f'(seed {ex[k][0]})'); '-v' in sys.argv and print('   ',plain(ex[k][1]).strip(),'\n  =>',plain(ex[k][2]).strip())
