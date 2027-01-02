#!/usr/bin/env python3
"""ways.py NEWLANGC... [--random SEED COUNT] [--run N] [--keep] -- functions with every way out, judged against the truth and never against an older compiler (#2713, #2710).
A random function of two bools, a number, a struct with a bool and an Option: ifs, matches, loops (with a number, and perhaps a bool or a number, carried), nested, with `return` in the arms, on the side that goes on, on the side that stops, before and after. The result goes back as a number, in a struct, in an Option or through a ref<write>. The caller looks up a table with it.
The truth: every input is run through a model in Python; wrong means that some input reads outside the table."""
import collections,itertools,os,random,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
a=sys.argv[1:]; seed,count,nrun,keep=1,3000,150,False
if '--random' in a: i=a.index('--random'); seed,count=int(a[i+1]),int(a[i+2]); del a[i:i+3]
if '--run' in a: i=a.index('--run'); nrun=int(a[i+1]); del a[i:i+2]
if '--keep' in a: a.remove('--keep'); keep=True
CS=a; N=lambda k:f'usize({k})'
class Ret(Exception): pass
op=lambda t:'{ '+t[1:]+' }' if t[0]=='~' else t      # some steps in a row: as an operand they need a block
class G:
    def __init__(s,sd): s.r=random.Random(sd); s.n=0; s.kind=s.r.choice(['number','number','struct','option','ref']); s.L=s.r.choice([3,4,4,5]); s.ways=s.r.choice([0,1,1,2,3]); s.budget=s.r.choice([2,3,4,5]); s.loops=0
    def name(s,p): s.n+=1; return f'{p}{s.n}'
    def cond(s,V,B):
        r=s.r; k=r.random()
        if k<.62:
            x=r.choice(B); return (x[0],x[1]) if r.random()<.65 else ('!'+x[0],lambda e,f=x[1]:not f(e))
        if k<.72 and len(B)>1:
            x,y=r.sample(B,2); o=r.choice(['&&','||']); return f'{x[0]} {o} {y[0]}',(lambda e,f=x[1],g=y[1]:f(e) and g(e)) if o=='&&' else (lambda e,f=x[1],g=y[1]:f(e) or g(e))
        x=r.choice(V+['c']); m=r.choice([1,2,3,4]); o=r.choice(['<','==','>'])
        return f'{x} {o} {N(m)}',lambda e:{'<':e[x]<m,'==':e[x]==m,'>':e[x]>m}[o]
    def leaf(s,V):
        r=s.r
        if V and r.random()<.45: x=r.choice(V); return x,lambda e:e[x]
        m=r.choice([0,1,1,2,2,2,2,3,3]+[s.L+4]*(r.random()<.35)); return N(m),lambda e:m
    def back(s,V):                                  # a return, in the shape of the result
        t,f=s.leaf(V) if s.r.random()<.5 else (N(9),lambda e:9)
        def go(e): raise Ret(f(e))
        return s.wrap(t,True),go
    def wrap(s,t,ret):
        if s.kind=='number': x=t; p=''
        elif s.kind=='struct': x=f'P {{ k: u8(1), v: {t} }}'; p=''
        elif s.kind=='option': x=f'Option<usize>::Some({t})'; p=''
        else: x='unit'; p=f'store(w, {t}); '
        return p+(f'return {x};' if ret else x)
    def maybe(s,V,B):                               # a statement that may leave
        if s.ways<=0 or s.r.random()<.35: return '',lambda e:None
        s.ways-=1; c,f=s.cond(V,B); t,g=s.back(V)
        if s.r.random()<.7: return f'if ({c}) {{ {t} }} else {{ unit }}; ',lambda e:g(e) if f(e) else None
        return f'if ({c}) {{ unit }} else {{ {t} }}; ',lambda e:None if f(e) else g(e)
    def ex(s,V,B):
        r=s.r; s.budget-=1
        if s.budget<0: return s.leaf(V)
        k=r.choice(['if','if','loop','loop','loop','let','match','early'])
        if k=='loop' and s.loops>=3: k='if'
        if k=='if':
            c,f=s.cond(V,B); (m,mf),(n,nf)=s.maybe(V,B),s.maybe(V,B); (t,tf),(u,uf)=s.ex(V,B),s.ex(V,B)
            return f'if ({c}) {{ {m}{t} }} else {{ {n}{u} }}',lambda e:(mf(e),tf(e))[1] if f(e) else (nf(e),uf(e))[1]
        if k=='let':
            x=s.name('v'); (t,tf),(u,uf)=s.ex(V,B),s.ex(V+[x],B); return f'~let {x} = {op(t)}; {u}',lambda e:uf({**e,x:tf(e)})
        if k=='early': (m,mf),(t,tf)=s.maybe(V,B),s.ex(V,B); return '~'*bool(m)+m+t,lambda e:(mf(e),tf(e))[1]
        if k=='match':
            x=s.name('o'); (m,mf),(n,nf)=s.maybe(V,B),s.maybe(V,B); (t,tf),(u,uf)=s.ex(V,B),s.ex(V,B+[(x,lambda e:e[x])])
            return f'match o {{ None => {{ {m}{t} }}, Some({x}) => {{ {n}{u} }}, }}',lambda e:(mf(e),tf(e))[1] if e['o'] is None else (lambda d:(nf(d),uf(d))[1])({**e,x:e['o']})
        s.loops+=1; i=s.name('n'); lo,hi=r.choice([0,0,0,1]),r.choice([1,2,2,3,4]); two=r.choice([None,None,'bool','number']); j=s.name('j'); W=V+[i]; C=list(B); st=''; nx=''; first=lambda e:None; nextj=lambda e:None
        if two=='bool':
            q=r.choice(B); C.append((j,lambda e:e[j])); st=f', {j} = {q[0]}'; first=q[1]; z=r.choice(['same','turn','other']); q2=r.choice(B); nx=', '+{'same':j,'turn':'!'+j,'other':q2[0]}[z]; nextj=lambda e:{'same':e[j],'turn':not e[j],'other':q2[1](e)}[z]
        if two=='number': W=W+[j]; t0,first=s.leaf(V); st=f', {j} = {t0}'; t1,nextj=s.leaf(W); nx=', '+t1
        (m,mf),(n,nf)=s.maybe(W,C),s.maybe(W,C); mid,midf='',lambda e:None
        if r.random()<.2: y=s.name('y'); t,tf=s.ex(W,C); mid=f'let {y} = {op(t)}; '; midf=tf
        t,tf=s.ex(W,C) if r.random()<.3 else s.leaf(W)
        def go(e):
            e={**e,i:lo}; 
            if two: e[j]=first(e)
            while True:
                if e[i]<hi: midf(e); mf(e); q=nextj(e); e={**e,i:e[i]+1,**({j:q} if two else {})}
                else: nf(e); return tf(e)
        return f'loop ({i} = {N(lo)}{st}) {{ if ({i} < {N(hi)}) {{ {mid}{m}continue({i} + {N(1)}{nx}); }} else {{ {n}break {op(t)}; }} }}',go
def make(sd):
    g=G(sd); B=[('b',lambda e:e['b']),('b',lambda e:e['b']),('d',lambda e:e['d']),('h',lambda e:e['h'])]
    t,f=g.ex([],B); x='r_'; k=g.kind; ty={'number':'usize','struct':'P','option':'Option<usize>','ref':'unit'}[k]
    fn=f'fn f(b: bool, d: bool, c: usize, s: S, o: Option<bool>{", w: ref<write,usize>" if k=="ref" else ""}) -> {ty} {{ let S {{ k: k0, t: h }} = s; let {x} = {op(t)}; {g.wrap(x,False)} }}\n'
    arg=g.r.choice(['b, d, c, s, o']*4+['true, d, c, s, o','b, b, c, s, o','false, b, c, s, o','d, b, c, s, Option<bool>::Some(b)'])
    def truth(b,d,c,h,o):
        A={'true, d, c, s, o':(True,d,o),'b, b, c, s, o':(b,b,o),'false, b, c, s, o':(False,b,o),'d, b, c, s, Option<bool>::Some(b)':(d,b,b)}.get(arg,(b,d,o))
        try: return f(dict(b=A[0],d=A[1],c=c,h=h,o=A[2]))
        except Ret as q: return q.args[0]
    I=list(itertools.product((False,True),(False,True),range(6),(False,True),(None,False,True))); R=[truth(*q) for q in I]
    look=f'let t_ = Array<u8,{g.L}>{{{", ".join("u8(%d)"%(10+i) for i in range(g.L))}}}; loan_read(t_) {{ |q_| read(element(array_span(q_), v_)) }}'
    fn=fn.replace('~','')
    call={'number':f'let v_ = f({arg}); ','struct':f'let P {{ k: k_, v: v_ }} = f({arg}); ','option':f'let v_ = match f({arg}) {{ None => {{ usize(0) }}, Some(u_) => {{ u_ }}, }}; ','ref':f'let n_ = usize(0); loan_write(n_) {{ |w| f({arg}, w) }}; let v_ = n_; '}[k]
    src='struct S { k: u8, t: bool }\nstruct P { k: u8, v: usize }\n'+fn+f'export(c) fn go(b: bool, d: bool, c: usize, h: bool, y: u8) -> u8 {{ let s = S {{ k: u8(0), t: h }}; let o = if (y == u8(0)) {{ Option<bool>::None }} else {{ Option<bool>::Some(y == u8(2)) }}; {call}{look} }}\n'
    return src,max(R)>=g.L,[10+v for v in R],k
if __name__=='__main__':
    P=[make(seed+i) for i in range(count)]; W=tempfile.mkdtemp(prefix='ways-')
    for i,p in enumerate(P): open(f'{W}/{i}.nl','w').write(p[0])
    def ck(j):
        q=subprocess.run([j[0],'--check',f'{W}/{j[1]}.nl'],capture_output=True,text=True); return 'accepted' if not q.returncode else (re.findall(r'\[([A-Z0-9-]+)',q.stderr) or [str(q.returncode)])[0]
    def run(i):
        d=f'{W}/r{i}'; os.mkdir(d); q=subprocess.run([CS[0],'--emit-c-library','q',f'{W}/{i}.nl'],cwd=d,capture_output=True,text=True)
        if q.returncode: return 'no C',seed+i
        open(d+'/m.c','w').write('#include "q.h"\n#include <stdio.h>\nint main(void){for(int b=0;b<2;b++)for(int d=0;d<2;d++)for(int c=0;c<6;c++)for(int h=0;h<2;h++)for(int y=0;y<3;y++)printf("%d ",(int)go(b,d,c,h,y));}\n')
        g=subprocess.run('gcc -w -fsanitize=address,undefined m.c q.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True)
        return ('ran' if not g.returncode and list(map(int,g.stdout.split()))==P[i][2] else 'DIFFERS '+g.stderr[:150]),seed+i
    print('programs',count,'right',sum(not p[1] for p in P),dict(collections.Counter(p[3] for p in P)))
    with ThreadPoolExecutor(3) as E:
        A={}
        for c in CS:
            r=A[c]=list(E.map(ck,[(c,i) for i in range(count)])); n=os.path.basename(c); bad=[seed+i for i,p in enumerate(P) if p[1] and r[i]=='accepted']
            for w,g in((False,'right'),(True,'wrong')): print(n,g,dict(collections.Counter(r[i] for i,p in enumerate(P) if p[1]==w).most_common(7)))
            print(n,'WRONG ACCEPTED',len(bad),dict(collections.Counter(P[i-seed][3] for i in bad)),bad[:8])
            if c!=CS[0]: l=[seed+i for i,p in enumerate(P) if not p[1] and r[i]=='accepted'!=A[CS[0]][i]]; print('  LOST against it',len(l),l[:8],'gained',sum(not p[1] and r[i]!='accepted'==A[CS[0]][i] for i,p in enumerate(P)))
        ok=[i for i,p in enumerate(P) if not p[1] and A[CS[0]][i]=='accepted'][:nrun]; q=list(E.map(run,ok)); print('run',dict(collections.Counter(x[0][:7] for x in q)),[x for x in q if x[0]!='ran'][:4])
    print(W) if keep else subprocess.run(['rm','-rf',W])
