#!/usr/bin/env python3
"""again.py NEW [OLD...] [--random SEED COUNT] [--keep DIR] [--via u,f,w,g,ug] -- a function follows the link of a `ptr` a second time, after an arm,
a loop, a match, a call or an early return has changed something (#2697, cycle 36).
Without --random: every container x change x what was followed before x what is done after x two callers. Each function is called once; then the
caller relies on a number: on what it can be at most (right), or on the value from before the call where the function changed it (wrong).
A model in Python runs both values of the bool and says which is which. One in RUN (8) accepted right programs runs under ASan and UBSan."""
import collections,itertools,os,random,re,subprocess,sys,tempfile,pathlib
from concurrent.futures import ThreadPoolExecutor
M=2**64-1; D='d: ref<read,LifetimeDomain>'
class Ret(Exception): pass
class T:
    """text of a body, and its helpers"""
    def __init__(s): s.k=0; s.h=[]
    def n(s,p): s.k+=1; return f'{p}{s.k}'
    def seq(s,B,e): return ' '.join(s.st(x,e)+';' for x in B)+' unit'
    def st(s,x,e):
        o=x[0]; g=lambda i:e[x[i]]
        if o=='w': w=s.n('w'); return f'{{ let {w} = ref_from_ptr(write, {g(1)}, d); store({w}@{x[3]}, usize({x[2]})) }}'
        if o=='link': w=s.n('w'); return f'{{ let {w} = ref_from_ptr(write, {g(1)}, d); store({w}@next, Option<ptr<Node>>::Some({g(2)})) }}'
        if o=='cut': w=s.n('w'); return f'{{ let {w} = ref_from_ptr(write, {g(1)}, d); store({w}@next, Option<ptr<Node>>::None) }}'
        if o=='cp': r,v,w=s.n('r'),s.n('v'),s.n('w'); return f'{{ let {v} = {{ let {r} = ref_from_ptr(read, {g(2)}, d); read({r}@a) }}; let {w} = ref_from_ptr(write, {g(1)}, d); store({w}@a, {v}) }}'
        if o=='fol':
            r,l,t=s.n('r'),s.n('l'),s.n('t'); return f'{{ let {l} = {{ let {r} = ref_from_ptr(read, {g(1)}, d); read({r}@next) }}; match {l} {{ None => {{ unit }}, Some({t}) => {{ {s.seq(x[3],{**e,x[2]:t})} }}, }} }}'
        if o=='if': return f'if ({s.cond(x[1],e)}) {{ {s.seq(x[2],e)} }} else {{ {s.seq(x[3],e)} }}'
        if o=='loop': i=s.n('ix'); return f'loop ({i} = usize(0)) {{ if ({i} < usize(2)) {{ {s.seq(x[1],e)}; continue({i} + usize(1)); }} else {{ break unit; }} }}'
        if o=='call':
            f=s.n('helper'); ks=list(e); E={k:f'h{k}' for k in ks}; t=s.seq(x[1],E)
            s.h.append(f'fn {f}({", ".join(f"{E[k]}: ptr<Node>" for k in ks)}, c: bool, {D}) -> unit {{ {t} }}'); return f'{f}({", ".join(e[k] for k in ks)}, c, d)'
        if o=='ret': return f'if ({s.cond(x[1],e)}) {{ {s.seq(x[2],e)}; return unit; }} else {{ unit }}'
    def cond(s,c,e):
        if c in('c','!c'): return c
        r=s.n('r'); return f'{{ let {r} = ref_from_ptr(read, {e[c[0]]}, d); read({r}@a) < usize({c[1]}) }}'
def run(B,e,W,c):
    for x in B:
        o=x[0]; N=lambda i:W[e[x[i]]]; t=lambda k:c if k=='c' else not c if k=='!c' else W[e[k[0]]]['a']<k[1]
        if o=='w': N(1)[x[3]]=x[2]
        elif o=='link': N(1)['next']=e[x[2]]
        elif o=='cut': N(1)['next']=None
        elif o=='cp': N(1)['a']=N(2)['a']
        elif o=='fol':
            if N(1)['next'] is not None: run(x[3],{**e,x[2]:N(1)['next']},W,c)
        elif o=='if': run(x[2] if t(x[1]) else x[3],e,W,c)
        elif o=='loop': run(x[1],e,W,c); run(x[1],e,W,c)
        elif o=='call':
            try: run(x[1],e,W,c)
            except Ret: pass
        elif o=='ret':
            if t(x[1]): run(x[2],e,W,c); raise Ret
START={'x':1,'y':2,'z':3}
def world(y,z): return {n:{'a':START[n],'b':START[n]+3,'next':None} for n in START}|{'y':{'a':2,'b':5,'next':y}}|({'z':{'a':3,'b':6,'next':z}})
def after(B,links,args,c):
    W=world(*links); 
    try: run(B,dict(zip('pq',args)),W,c)
    except Ret: pass
    return W
def get(n,f): return f'{{ let r = ref_from_ptr(read, {n}, s); read(r@{f}) }}'
def program(B,links,args,rely):
    """rely: [(node, field, at most)] after the call"""
    t=T(); body=t.seq(B,{'p':'p','q':'q'}); L=[]
    opt=lambda l:f'Option<ptr<Node>>::Some({l})' if l else 'Option<ptr<Node>>::None'
    pre='let d = lifetime_domain(); ';undo=''
    for n in 'xyz':
        pre+=f'let g{n} = match try_allocate_one<Node>() {{ None => {{ {undo} finalize_domain(d); return usize(999); }}, Some(g) => {{ g }}, }}; let OneBacking {{ allocation: m{n}, raw: w{n} }} = g{n}; let i{n} = into_slot<Node>(w{n}); let {n} = loan_read(d) {{ |s| initialize(i{n}, Node {{ a: usize({START[n]}), b: usize({START[n]+3}), next: {opt(None)} }}, s) }};\n  '
        undo+=f'let u{n} = loan_exclusive_read(d) {{ |t| destroy({n}, t) }}; deallocate(m{n}, erase_slot<Node>(u{n})); '
    for n,l in zip('yz',links):
        if l: pre+=f'loan_read(d) {{ |s| let w = ref_from_ptr(write, {n}, s); store(w@next, {opt(l)}) }};\n  '
    pre+=f'loan_read(d) {{ |s| f({args[0]}, {args[1]}, c, s) }};\n  '; out=[]
    for i,(n,f,k) in enumerate(rely): pre+=f'let v{i} = loan_read(d) {{ |s| {get(n,f)} }}; let o{i} = v{i} + usize({M-k});\n  '; out.append(f'v{i}')
    s='usize(0)'
    for i,v in enumerate(out): pre+=f'let a{i} = {{ {v} % usize(100) }} + {s}; '; s=f'a{i}'
    return 'struct Node { a: usize, b: usize, next: Option<ptr<Node>> }\n'+'\n'.join([*t.h,f'fn f(p: ptr<Node>, q: ptr<Node>, c: bool, {D}) -> unit {{ {body} }}'])+f'\nexport(c) fn go(c: bool) -> usize {{\n  {pre}{undo}finalize_domain(d); {s}\n}}\n'
CH={ # what is changed where the first look may be lost
'follow, relink':[('fol','q','m',[('w','m',4,'b')]),('link','q','p')],'relink':[('link','q','p')],'relink, follow':[('link','q','p'),('fol','q','m',[('w','m',4,'b')])],
'follow, cut':[('fol','q','m',[('w','m',4,'b')]),('cut','q')],'number behind':[('fol','q','m',[('w','m',50,'a')])],'relink behind':[('fol','q','m',[('link','m','p')])],
'follow, relink, back':[('fol','q','m',[('link','q','p'),('link','q','m')])],'relink inside':[('fol','q','m',[('link','q','p'),('w','m',4,'b')])],
'copy behind':[('fol','q','m',[('cp','m','p')]),('link','q','p')]}
CO={'if':lambda b:[('if','c',b,[])],'else':lambda b:[('if','c',[],b)],'both':lambda b:[('if','c',b,[('fol','q','m',[('w','m',5,'b')])])],'number':lambda b:[('if',('p',2),b,[])],
'loop':lambda b:[('loop',b)],'loop if':lambda b:[('loop',[('if','c',b,[])])],'match':lambda b:[('fol','q','o',b)],'call':lambda b:[('call',b)],'call in if':lambda b:[('if','c',[('call',b)],[])],
'if twice':lambda b:[('if','c',[('if',('p',2),b,[])],[])],'return':lambda b:[('if','c',b,[]),('ret','!c',[('w','p',6,'b')])],'plain':lambda b:b}
BE={'nothing':[],'followed':[('fol','q','k',[('w','k',7,'b')])],'read':[('fol','q','k',[])]}
AF={'write behind':[('fol','q','n',[('w','n',60,'a')])],'write two behind':[('fol','q','n',[('fol','n','j',[('w','j',61,'a')])])],'copy from behind':[('fol','q','n',[('w','n',62,'a'),('cp','p','n')])],
'relink behind':[('fol','q','n',[('link','n','q'),('fol','n','j',[('w','j',63,'a')])])],'call':[('call',[('fol','q','n',[('w','n',64,'a')])])],'in if':[('if','c',[('fol','q','n',[('w','n',65,'a')])],[])]}
CALL=[(('z',None),('x','y')),(('z','x'),('x','y')),((None,None),('x','y')),(('z','y'),('y','y'))]
def cases(B,links,args,name):
    W=[after(B,links,args,c) for c in(False,True)]; top={(n,f):max(w[n][f] for w in W) for n in 'xyz' for f in 'ab'}
    old={(n,f):START[n]+3*(f=='b') for n in 'xyz' for f in 'ab'}; full=[(n,f,top[n,f]) for n in 'xyz' for f in 'ab']
    want=[sum(w[n][f]%100 for n,f,_ in full) for w in W]
    yield name+' | right',program(B,links,args,full),want
    for k in top:
        if top[k]>old[k]: yield f'{name} | trusts the old {k[0]}.{k[1]}',program(B,links,args,[(*k,old[k])]),None
def systematic():
    for (bn,b),(cn,c),(hn,h),(an,a) in itertools.product(BE.items(),CO.items(),CH.items(),AF.items()):
        for i,(l,g) in enumerate(CALL[:2] if an!='write behind' else CALL): yield from cases(b+c(h)+a,l,g,f'{bn} / {cn} / {hn} / {an} / {i}')
def rnd(seed):
    r=random.Random(f'again {seed}'); k=[0]
    def body(names,d,n):
        o=[]
        for _ in range(n):
            x=r.random(); p=r.choice(names); q=r.choice(names)
            if x<.16: o.append(('w',p,r.choice([8,20,70]),r.choice('aab')))
            elif x<.36: o.append(('link',p,q))
            elif x<.40: o.append(('cut',p))
            elif x<.45: o.append(('cp',p,q))
            elif d==0: continue
            elif x<.72: k[0]+=1; m=f'e{k[0]}'; o.append(('fol',p,m,body([*names,m],d-1,r.randint(0,2))))
            elif x<.88: o.append(('if',r.choice(['c','!c',(p,r.choice([2,3,9]))]),body(names,d-1,r.randint(1,2)),body(names,d-1,r.randint(0,1))))
            elif x<.92: o.append(('loop',body(names,d-1,r.randint(1,2))))
            elif x<.97: o.append(('call',body(names,d-1,r.randint(1,2))))
            else: o.append(('ret',r.choice(['c','!c']),body(names,d-1,1)))
        return o
    l,g=r.choice(CALL); return list(cases(body(['p','q'],3,r.randint(3,5)),l,g,f'random {seed}'))
VIA={'u':[(r'(?<!unchecked )ref_from_ptr\(read','unchecked ref_from_ptr(read')],'g':[(r'read\((r\d+@a)\)',r'getn(\1)'),(r'read\((r\d+@next)\)',r'getl(\1)')],
 'f':[(r'store\((w\d+@next), ',r'setl(\1, '),(r'store\((w\d+@[ab]), ',r'setn(\1, ')],'w':[(r'store\((w\d+)@(next|a|b), ',r'put\2(\1, ')]}
def via(t,how):
    """--via: the same program, with every access of the functions (not of the caller) written another way: u a ref to read that the author vouches for, f a write to a field through a function, w a write through a function that gets the whole node, g a read through a function"""
    i=t.index('\nexport(c)'); j=t.index('\n')+1; b=t[j:i]
    for h in how:
        for a,c in VIA[h]: b=re.sub(a,c,b)
    F=['fn setn(r: ref<write,usize>, v: usize) -> unit { store(r, v) }','fn setl(r: ref<write,Option<ptr<Node>>>, v: Option<ptr<Node>>) -> unit { store(r, v) }','fn getn(r: ref<read,usize>) -> usize { read(r) }','fn getl(r: ref<read,Option<ptr<Node>>>) -> Option<ptr<Node>> { read(r) }','fn putnext(r: ref<write,Node>, v: Option<ptr<Node>>) -> unit { store(r@next, v) }','fn puta(r: ref<write,Node>, v: usize) -> unit { store(r@a, v) }','fn putb(r: ref<write,Node>, v: usize) -> unit { store(r@b, v) }']
    return t[:j]+'\n'.join(f for f in F if f[3:f.index('(')]+'(' in b)+'\n'+b+t[i:]
MAIN='#include <stdio.h>\n#include "l.h"\nint main(void){printf("%zu %zu\\n",go(0),go(1));return 0;}\n'
def one(a):
    i,(name,t,want)=a
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t); o=[]
        for v in V:
            q=subprocess.run([v,'--check',d+'/a.nl'],capture_output=True,text=True,timeout=120); m=re.search(r'\[([A-Z0-9-]+)\]: ?(.*)',q.stderr); o.append('ok' if q.returncode==0 else (m[1] if m else f'EXIT {q.returncode} '+q.stderr[:80]))
        ran=''
        if o[0]=='ok' and (want is None or i%RUN==0 or 'ok' not in o[1:2]):
            q=subprocess.run([V[0],'--emit-c-library','l','a.nl'],cwd=d,capture_output=True,text=True)
            if q.returncode: return name,want,o,'NO C '+q.stderr[:150]
            if want is not None:
                open(d+'/m.c','w').write(MAIN); q=subprocess.run('gcc -std=c17 -w -fsanitize=address,undefined -fno-sanitize-recover=all -I. m.c l*.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True)
                ran='ran' if q.returncode==0 and q.stdout.split()==[str(x) for x in want] else f'WRONG VALUE {q.stdout} {want} {q.stderr[:200]}'
    return name,want,o,ran
if __name__=='__main__':
    A=sys.argv[1:]; RUN=int(os.environ.get('RUN','8')); keep=None; P=None
    if '--keep' in A: i=A.index('--keep'); keep=pathlib.Path(A[i+1]); del A[i:i+2]
    how=None
    if '--via' in A: i=A.index('--via'); how=A[i+1].split(','); del A[i:i+2]
    if '--random' in A: i=A.index('--random'); s,n=int(A[i+1]),int(A[i+2]); del A[i:i+3]; P=[c for k in range(s,s+n) for c in rnd(k)]
    else: P=list(systematic())
    if how: P=[(f'{n} [{h}]',via(t,h),w) for h in how for n,t,w in P]
    V=[os.path.abspath(x) for x in A]; C=collections.Counter; X=list(ThreadPoolExecutor(4).map(one,enumerate(P))); text={n:t for n,t,_ in P}
    right=[x for x in X if x[1]]; wrong=[x for x in X if not x[1]]; print('programs',len(X),'right',len(right),'wrong',len(wrong))
    for i,v in enumerate(V):
        bad=[x[0] for x in wrong if x[2][i]=='ok']; print(f'{os.path.basename(v)}: right accepted {sum(x[2][i]=="ok" for x in right)} | WRONG ACCEPTED {len(bad)}',*bad[:6],sep='\n   ' if bad else ' ')
        print('   right refused:',C(x[2][i] for x in right if x[2][i]!='ok').most_common(6),'\n   wrong refused:',C(x[2][i] for x in wrong if x[2][i]!='ok').most_common(6))
        if keep:
            keep.mkdir(parents=True,exist_ok=True)
            for k in bad[:40]: (keep/(os.path.basename(v)+'-'+re.sub(r'\W+','_',k)+'.nl')).write_text(text[k])
    for i in range(1,len(V)):
        L=[x[0] for x in right if x[2][i]=='ok' and x[2][0]!='ok']; G=[x[0] for x in right if x[2][i]!='ok' and x[2][0]=='ok']; print('against',os.path.basename(V[i]),'LOST',len(L),L[:5],'gained',len(G),G[:3])
    print('run',C(x[3] for x in X if x[3]).most_common(4))
