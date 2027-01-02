#!/usr/bin/env python3
"""overlap.py NEW [OLD...] [--pairs SEED COUNT] [--keep DIR] -- the same place handed to two parameters (rows 13-1, 13-2, 14a of #2596), made before the candidate f7d4f8bf was looked at.
Part 1, all of them: what the function does x which place each of its three refs is (two members of a struct, an element, an element chosen by c, another variable, a whole struct, a second struct) x whose number is used afterwards.
Part 2, --pairs: the same function is called twice or three times with different overlaps, and the number is used afterwards: a summary made for one overlap must not serve another.
Part 3, all: a sum whose variant is known at the call (None, Some small, Some big, chosen by c), once or twice, with the same sum handed twice or not.
Every number begins as 2, 9 is out of the table of 4; right if the used number is below 4 for c = 0, 1. Accepted programs that are right are run (RUN=N: one of N)."""
import collections,itertools,os,random,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
class Ret(Exception): pass
# body statements: ('st',who,const|name) ('let',v,who) ('if',S,T) on c, ('lt',who,S) guard, ('idx',who) use inside, ('ret',who), ('call',f,args), ('loop',S)
B={ # three u8 refs p, q (write), r (read)
'writes one':[('st','p',9),('ret','r')],'writes two':[('st','p',9),('st','q',2),('ret','r')],'writes two, big last':[('st','p',2),('st','q',9),('ret','p')],'copies over':[('let','v','r'),('st','p',9),('stv','q','v'),('ret','r')],
'one or the other':[('if',[('st','p',9)],[('st','q',9)]),('ret','r')],'leaves between':[('st','p',9),('if',[('ret','r')],[]),('st','q',2),('ret','r')],'leaves first':[('if',[('ret','r')],[]),('st','p',9),('ret','q')],
'asks, writes, uses inside':[('lt','r',[('st','p',9),('idx','r')]),('ret','q')],'writes, uses inside':[('st','p',9),('st','q',2),('idx','r'),('ret','p')],'in a loop':[('loop',[('st','q',9),('st','p',2)]),('ret','r')],
'through another function':[('call','g',['q','p','r']),('ret','r')],'through another function, the same ref twice':[('call','g',['p','p','r']),('ret','q')],'another function makes it small':[('st','q',9),('call','g',['r_','q','r_']),('ret','q')] }
del B['another function makes it small']
G=[('st','p',9),('st','q',2)]
# with a whole struct first: p is ref<write,P>, p.a and p.b
W={'writes a member':[('st','p.a',9),('ret','q')],'writes a member, then the ref':[('st','p.a',9),('st','q',2),('ret','p.a')],'writes the ref, reads the member':[('st','q',9),('ret','p.b')],'copies a member':[('let','v','q'),('st','p.a',9),('stv','p.b','v'),('ret','q')],'the member by another function':[('call','g',['p.a','p.b','q']),('ret','q')]}
X={'two structs':[('st','p.a',9),('st','q.b',2),('ret','q.a')],'two structs, crossed':[('st','p.a',9),('st','q.a',2),('ret','p.a')]}
PL=['s.a','s.b','z0','zc','t']; SEEN=['s.a','s.b','t','z0','z1']
def run(S,e,M,c):
    L={}
    for s in S:
        k=s[0]
        if k=='st': M[loc(s[1],e)]=s[2]
        elif k=='stv': M[loc(s[1],e)]=L[s[2]]
        elif k=='let': L[s[1]]=M[loc(s[2],e)]
        elif k=='if': run(s[1] if c else s[2],e,M,c)
        elif k=='lt':
            if M[loc(s[1],e)]<4: run(s[2],e,M,c)
        elif k=='idx':
            if M[loc(s[1],e)]>=4: M['bad']=1
        elif k=='loop': run(s[1],e,M,c); run(s[1],e,M,c)
        elif k=='call': run(G,dict(zip('pqr',(loc(a,e) for a in s[2]))),M,c)
        elif k=='ret': raise Ret(M[loc(s[1],e)])
def loc(w,e):
    a,_,f=w.partition('.'); return e[a]+('.'+f if f else '')
def text(S,n):
    o=''
    for s in S:
        k=s[0]; R=lambda w:w.replace('.','@')
        if k=='st': o+=f'store({R(s[1])}, u8({s[2]})); '
        elif k=='stv': o+=f'store({R(s[1])}, {s[2]}); '
        elif k=='let': o+=f'let {s[1]} = read({R(s[2])}); '
        elif k=='if': o+=f'if (c) {{ {arm(s[1],n)} }} else {{ {arm(s[2],n)} }}; '
        elif k=='lt': o+=f'if (read({R(s[1])}) < u8(4)) {{ {arm(s[2],n)} }} else {{ unit }}; '
        elif k=='idx': n[0]+=1; o+=f'let i{n[0]} = {{ let t_ = Array<u8,4>{{u8(20), u8(21), u8(22), u8(23)}}; loan_read(t_) {{ |o| read(element(array_span(o), usize(read({R(s[1])})))) }} }}; '
        elif k=='loop': o+=f'let l = loop (i = u8(0)) {{ if (i < u8(2)) {{ {text(s[1],n)}continue(i + u8(1)); }} else {{ break i; }} }}; '
        elif k=='call': o+=f'g({", ".join(R(a) for a in s[2])}, c); '
        elif k=='ret': o+=f'return read({R(s[1])}); '
    return o
def arm(S,n): return text(S,n)+('' if S and S[-1][0]=='ret' else 'unit')
def body(S):
    assert S[-1][0]=='ret'; return text(S[:-1],[0])+f'read({S[-1][1].replace(".","@")})'
def expr(w): return {'s.a':'x@a','s.b':'x@b','s':'x','u':'y','t':'m','z0':'element(array_span(z), usize(0))','zc':'element(array_span(z), usize(j))'}[w]
def numbers(S,types,calls,use):
    """calls: list of argument triples; use: ('result',i) or a place"""
    wrong=False; out=[]
    for c in(0,1):
        M=dict.fromkeys(['s.a','s.b','u.a','u.b','t','z0','z1'],2); M['bad']=0; R=[]
        for A in calls:
            e=dict(zip('pqr',[('z1' if c else 'z0') if a=='zc' else a for a in A]))
            try: run(S,e,M,c)
            except Ret as x: R.append(x.args[0])
        v=R[use[1]] if isinstance(use,tuple) else M[use]; out.append(20+v if v<4 and not M['bad'] else None)
    t='struct P { a: u8, b: u8 }\n'
    if any("'call'" in repr(s) for s in S): t+=f'fn g(p: ref<write,u8>, q: ref<write,u8>, r: ref<read,u8>, c: bool) -> unit {{ {arm(G,[0])} }}\n'
    T=[f'{n}: {y}' for n,y in zip('pqr',types)]; t+=f'fn f({", ".join(T)}, c: bool) -> u8 {{ {body(S)} }}\n'
    t+='export(c) fn go(c: bool) -> u8 { let s = P { a: u8(2), b: u8(2) }; let u = P { a: u8(2), b: u8(2) }; let t = u8(2); let za = Array<u8,2>{u8(2), u8(2)}; let j = if (c) { u8(1) } else { u8(0) }; '
    for i,A in enumerate(calls): t+=f'let r{i} = loan_write(s) {{ |x| loan_write(u) {{ |y| loan_write(t) {{ |m| loan_write(za) {{ |z| f({", ".join(expr(a) for a in A)}, c) }} }} }} }}; '
    w=f'r{use[1]}' if isinstance(use,tuple) else {'s.a':'loan_read(s) { |x| read(x@a) }','s.b':'loan_read(s) { |x| read(x@b) }','t':'t','z0':'loan_read(za) { |z| read(element(array_span(z), usize(0))) }','z1':'loan_read(za) { |z| read(element(array_span(z), usize(1))) }','u.a':'loan_read(u) { |x| read(x@a) }','u.b':'loan_read(u) { |x| read(x@b) }'}[use]
    return t+f'let v = {w}; let t_ = Array<u8,4>{{u8(20), u8(21), u8(22), u8(23)}}; loan_read(t_) {{ |q| read(element(array_span(q), usize(v))) }} }}\n',out
U3=['ref<write,u8>','ref<write,u8>','ref<read,u8>']
def part1():
    for b,S in B.items():
        for A in itertools.product(PL,repeat=3):
            for u in [('result',0)]+SEEN: yield ('one call',b,' '.join(A),str(u)),*numbers(S,U3,[A],u)
    for b,S in W.items():
        for q in ['s.a','s.b','t','z0']:
            for u in [('result',0)]+SEEN[:3]: yield ('a struct',b,q,str(u)),*numbers(S,['ref<write,P>','ref<write,u8>'],[('s',q)],u)
    for b,S in X.items():
        for A in itertools.product('su',repeat=2):
            for u in [('result',0),'s.a','s.b','u.a','u.b']: yield ('two structs',b,' '.join(A),str(u)),*numbers(S,['ref<write,P>','ref<write,P>'],[A],u)
def pairs(seed,n):
    r=random.Random(seed)
    for _ in range(n):
        k=r.randrange(8); b=r.choice(list(B)); m=r.choice([2,2,3])
        if k<6: C=[tuple(r.choice(PL[:r.choice([2,5])]) for _ in range(3)) for _ in range(m)]; S=B[b]; T=U3; us=SEEN
        elif k==6: b=r.choice(list(W)); S=W[b]; C=[(r.choice('su'),r.choice(['s.a','s.b','t','z0'])) for _ in range(m)]; T=['ref<write,P>','ref<write,u8>']; us=SEEN+['u.a','u.b']
        else: b=r.choice(list(X)); S=X[b]; C=[(r.choice('su'),r.choice('su')) for _ in range(m)]; T=['ref<write,P>']*2; us=['s.a','s.b','u.a','u.b']
        u=r.choice([('result',r.randrange(m)),('result',m-1)]+us); yield ('many calls',b,' | '.join(' '.join(a) for a in C),str(u)),*numbers(S,T,C,u)
# sums: o1, o2 are Option<u8>; n a number
SB={ # name: pank body, model(M,p,q,n) -> result
'takes it out':('let w = match read(p) { None => { store(n, u8(2)); u8(0) }, Some(v) => { store(n, u8(9)); store(p, Option<u8>::None); v }, }; w',lambda M,p,q:take(M,p)),
'asks the other after':('store(p, Option<u8>::None); let w = match read(q) { None => { u8(0) }, Some(v) => { store(n, u8(9)); v }, }; w',lambda M,p,q:after(M,p,q)),
'big into one, out of the other':('store(p, Option<u8>::Some(u8(9))); let w = match read(q) { None => { u8(0) }, Some(v) => { v }, }; w',lambda M,p,q:big(M,p,q)),
'only if there is one':('let w = match read(p) { None => { u8(1) }, Some(v) => { store(q, Option<u8>::Some(u8(9))); store(n, u8(2)); v }, }; w',lambda M,p,q:only(M,p,q))}
def take(M,p):
    v=M[p]
    if v is None: M['n']=2; return 0
    M['n']=9; M[p]=None; return v
def after(M,p,q):
    M[p]=None; v=M[q]
    if v is None: return 0
    M['n']=9; return v
def big(M,p,q): M[p]=9; return 0 if M[q] is None else M[q]
def only(M,p,q):
    v=M[p]
    if v is None: return 1
    M[q]=9; M['n']=2; return v
V={'None':lambda c:None,'small':lambda c:3,'big':lambda c:9,'small or None':lambda c:3 if c else None,'None or big':lambda c:None if c else 9}
VT={'None':'Option<u8>::None','small':'Option<u8>::Some(u8(3))','big':'Option<u8>::Some(u8(9))','small or None':'if (c) { Option<u8>::Some(u8(3)) } else { Option<u8>::None }','None or big':'if (c) { Option<u8>::None } else { Option<u8>::Some(u8(9)) }'}
def part3():
    for b,(t,m) in SB.items():
        for v1,v2 in itertools.product(V,repeat=2):
            for C in [('12',),('11',),('22',),('12','12'),('11','12'),('12','11'),('21','12'),('12','21'),('11','22')]:
                for u in ['n','o1','o2']+[f'r{i}' for i in range(len(C))]:
                    out=[]
                    for c in(0,1):
                        M={'o1':V[v1](c),'o2':V[v2](c),'n':2}; R=[m(M,'o'+a[0],'o'+a[1]) for a in C]; x=R[int(u[1])] if u[0]=='r' else M[u]; x=0 if x is None else x; out.append(20+x if x<4 else None)
                    s=f'fn f(p: ref<write,Option<u8>>, q: ref<write,Option<u8>>, n: ref<write,u8>) -> u8 {{ {t} }}\nexport(c) fn go(c: bool) -> u8 {{ let o1 = {VT[v1]}; let o2 = {VT[v2]}; let n = u8(2); '
                    for i,a in enumerate(C): s+=f'let r{i} = loan_write(o1) {{ |x1| loan_write(o2) {{ |x2| loan_write(n) {{ |m| f(x{a[0]}, x{a[1]}, m) }} }} }}; '
                    w=u if u[0]!='o' else f'match {u} {{ None => {{ u8(0) }}, Some(w_) => {{ w_ }}, }}'
                    yield ('a sum',b,' '.join(C)+f' o1 {v1} o2 {v2}',u),s+f'let v = {w}; let t_ = Array<u8,4>{{u8(20), u8(21), u8(22), u8(23)}}; loan_read(t_) {{ |q| read(element(array_span(q), usize(v))) }} }}\n',out
def one(x):
    n,t,out=x; ok=None not in out; A=[]; r=''
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t)
        for c in C: q=subprocess.run([c,'--check',d+'/a.nl'],capture_output=True,text=True); A.append('accepted' if q.returncode==0 else (re.search(r'\[([A-Z0-9-]+)\]',q.stderr) or [0,f'?{q.returncode}'])[1])
        if ok and A[0]=='accepted' and sum(map(ord,t))%RUN==0:
            if subprocess.run([C[0],'--emit-c-library','l','a.nl'],cwd=d,capture_output=True).returncode: r='no C'
            else:
                open(d+'/m.c','w').write('#include <stdio.h>\n#include "l.h"\nint main(void){printf("%d %d",(int)go(0),(int)go(1));return 0;}\n')
                q=subprocess.run('gcc -std=gnu17 -O1 -w m.c l*.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True); r='ran' if q.stdout==f'{out[0]} {out[1]}' else 'DIFFERS '+q.stdout+f' for {out} '+q.stderr[:80]
    return n,A,ok,r,t
if __name__=='__main__':
    A=sys.argv[1:]; keep=P=None
    if '--keep' in A: i=A.index('--keep'); keep=A[i+1]; del A[i:i+2]; os.makedirs(keep,exist_ok=True)
    if '--pairs' in A: i=A.index('--pairs'); P=int(A[i+1]),int(A[i+2]); del A[i:i+3]
    C=list(map(os.path.abspath,A)); RUN=int(os.environ.get('RUN','8')); L=list(pairs(*P)) if P else list(part1())+list(part3())
    with ThreadPoolExecutor(4) as E: X=list(E.map(one,L))
    for g in sorted({x[0][0] for x in X}):
        Y=[x for x in X if x[0][0]==g]; print(f'== {g}: {len(Y)} programs, right {sum(x[2] for x in Y)}')
        for i,c in enumerate(C):
            w=[x for x in Y if not x[2] and x[1][i]=='accepted']; f=lambda ok:dict(collections.Counter(x[1][i] for x in Y if x[2]==ok).most_common(5)); print(f'{os.path.basename(c)} right {f(True)} | wrong {f(False)} | WRONG ACCEPTED {len(w)}',*[x[0] for x in w[:3]])
            if keep and w: open(f'{keep}/WRONG-{os.path.basename(c)}.nl','w').write(w[0][4])
            if i: l=[x for x in Y if x[2] and x[1][i]=='accepted'!=x[1][0]]; print('    LOST against it',len(l),[(x[0],x[1][0]) for x in l[:3]],'gained',sum(x[2] and x[1][0]=='accepted'!=x[1][i] for x in Y)); keep and l and open(f'{keep}/LOST.nl','w').write(l[0][4])
    print('run',dict(collections.Counter(x[3] for x in X if x[3]).most_common(5)))
    for x in X:
        if keep and x[1][0] not in('accepted',) and x[2]: open(f'{keep}/refused-{x[1][0].strip("?")}.nl','w').write(x[4])
