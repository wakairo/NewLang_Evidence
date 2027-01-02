#!/usr/bin/env python3
"""cross.py NEW [OLD...] [--every N] [--from K] [--keep DIR] -- the product table of cycle 36 (#2596 issuecomment-8308141317, #2703):
what a function does to the links x how it is left x when the node behind the link is reached for the first time x what is done after the call x which arguments are the same node x the link before x whose number is used afterwards x where the caller stands.
Each program is one tree of statements; the same tree is printed as Pank and run by the interpreter here, for c = 0, 1. All numbers begin as 2, a write puts 9, and the number that is used is an index into a table of 4: right if it is 2 for both c.
--every N takes each N-th program (for a mutant), --from K begins at the K-th. --loops: the caller calls it in a loop of two rounds, or does all of it there (313,600 programs more). --wrapped: a function between the caller and it (235,200 more)."""
import collections,itertools,os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
DOM='d: ref<read,LifetimeDomain>'; PS='y: ptr<N>, x: ptr<N>, z: ptr<N>, c: bool, '+DOM
class Ret(Exception): pass
class Brk(Exception): pass
class Cont(Exception): pass
# statements: ('num',who) k=9; ('link',who,to); ('follow',who,var,S); ('if',S,T); ('unless',S); ('call',f,args); ('loop',S); ('ret',); ('brk',); ('cont',); ('look',who)
def text(S,n=None):
    n=n or [0]; o=''
    for s in S:
        k=s[0]
        if k=='num': o+=f'{{ let w_ = ref_from_ptr(write, {s[1]}, d); store(w_@k, u8(9)) }}; '
        elif k=='link': o+=f'{{ let w_ = ref_from_ptr(write, {s[1]}, d); store(w_@next, Option<ptr<N>>::{"Some("+s[2]+")" if s[2] else "None"}) }}; '
        elif k=='look': n[0]+=1; o+=f'let h{n[0]} = {{ let r_ = ref_from_ptr(read, {s[1]}, d); read(r_@k) }}; '
        elif k=='follow': n[0]+=1; m=n[0]; o+=f'let l{m} = {{ let r_ = ref_from_ptr(read, {s[1]}, d); read(r_@next) }}; match l{m} {{ None => {{ unit }}, Some({s[2]}) => {{ {arm(s[3],n)} }}, }}; '
        elif k=='if': o+=f'if (c) {{ {arm(s[1],n)} }} else {{ {arm(s[2],n)} }}; '
        elif k=='call': o+=f'{s[1]}({", ".join(s[2])}, c, d); '
        elif k=='loop': n[0]+=1; m=n[0]; o+=f'let q{m} = loop (i = u8(0)) {{ if (i < u8(2)) {{ {text(s[1],n)}'+('' if s[1] and s[1][-1][0] in('ret','brk','cont') else 'continue(i + u8(1)); ')+'} else { break i; } }; '
        elif k=='ret': o+='return unit; '
        elif k=='brk': o+='break i; '
        elif k=='cont': o+='continue(i + u8(1)); '
    return o
def arm(S,n): return text(S,n)+('' if S and S[-1][0] in('ret','brk','cont') else 'unit')
def run(S,e,M,c,F):   # e: name -> node; M: node -> [k, next]
    for s in S:
        k=s[0]
        if k=='num': M[e[s[1]]][0]=9
        elif k=='link': M[e[s[1]]][1]=s[2] and e[s[2]]
        elif k=='follow':
            t=M[e[s[1]]][1]
            if t: run(s[3],{**e,s[2]:t},M,c,F)
        elif k=='if': run(s[1] if c else s[2],e,M,c,F)
        elif k=='call':
            P,B=F[s[1]]
            try: run(B,dict(zip(P,(e[a] for a in s[2]))),M,c,F)
            except Ret: pass
        elif k=='loop':
            for _ in range(2):
                try: run(s[1],e,M,c,F)
                except Cont: pass
                except Brk: break
        elif k=='ret': raise Ret
        elif k=='brk': raise Brk
        elif k=='cont': raise Cont
ACT={'another link':[('link','y','z')],'no link':[('link','y',None)],'a link to itself':[('link','y','y')],'the links go round':[('link','y','z'),('link','z','x')],'a number behind the link':[('follow','y','t',[('num','t')])],'follows, then another link':[('follow','y','t',[('link','y','z')])],'another link, and its number':[('link','y','z'),('num','z')]}
EXIT={'always':lambda A,L:A,'an arm':lambda A,L:[('if',L+A,[])],'left before':lambda A,L:[('if',L,[('ret',)])]+A,'left after':lambda A,L:[('if',L+A+[('ret',)],[])],'left after, or another':lambda A,L:[('if',L+A+[('ret',)],[]),('link','y','x')],
'a loop, broken before':lambda A,L:[('loop',[('if',L,[('brk',)])]+A)],'a loop, broken after':lambda A,L:[('loop',[('if',L+A+[('brk',)],[])])],'a loop, its rest skipped':lambda A,L:[('loop',[('if',L,[('cont',)])]+A)],'left from a loop before':lambda A,L:[('loop',[('if',L,[('ret',)])]+A)],'left from a loop after':lambda A,L:[('loop',[('if',L+A+[('ret',)],[])])]}
SEE=[('follow','y','t',[('look','t')])]
REACH=('after the call','before the call','in the function, before it parts','on one way')
Y3=['y','x','z']
def after(w): return {'nothing':[],'a function writes behind the link':[('follow','y','t',[('call','put',['t'])])],'written behind the link':[('follow','y','t',[('num','t')])],'a function that may leave writes behind the link':[('follow','y','t',[('call','putl',['t'])])],
 'called again, then a function writes':[('call','set',Y3),('follow','y','t',[('call','put',['t'])])],'a link is put, then a function writes':[('link','y','x'),('follow','y','t',[('call','put',['t'])])],'two links on, a function writes':[('follow','y','t',[('follow','t','u',[('call','put',['u'])])])],
 'a function does all of it':[('call','far',['y'])]}[w]
AFTER=['nothing','a function writes behind the link','written behind the link','a function that may leave writes behind the link','called again, then a function writes','a link is put, then a function writes','two links on, a function writes','a function does all of it']
SAME={'three nodes':('y','x','z'),'x and z the same':('y','x','x'),'y and z the same':('y','x','y'),'y and x the same':('y','y','z')}
STYLES=('in a function of its own','in the entry')
LOOPS=('called in a loop of a function','called in a loop of the entry','all of it in a loop of a function','all of it in a loop of the entry')
WRAPPED=('through one more function, in a function of its own','through one more function, in the entry','through one more function, in a loop of the entry')
def programs(every=1,start=0,styles=STYLES):
    N=0
    for a,x,r,w,same,ini,style,who in itertools.product(ACT,EXIT,REACH,AFTER,SAME,('x','z',None),styles,'xyz'):
        if who=='z' and same=='y and x the same' and ini is None: continue
        N+=1
        if (N-1-start)%every: continue
        B=EXIT[x](ACT[a],SEE if r=='on one way' else []); B=(SEE if r=='in the function, before it parts' else [])+B
        F={'set':(Y3,B),'put':(['t'],[('num','t')]),'putl':(['t'],[('if',[],[('ret',)]),('num','t')]),'far':(['y'],[('follow','y','t',[('call','put',['t'])])])}
        W=(SEE if r=='before the call' else [])+[('call','set',Y3)]+after(w); 
        if style.startswith('through'):
            F['via']=(Y3,[('call','set',Y3)]); W=[('call','via',Y3) if s[:2]==('call','set') else s for s in W]
            if 'loop' in style: W=[('loop',[s]) if s[:2]==('call','via') else s for s in W]
        if style.startswith('called'): W=[('loop',[s]) if s[:2]==('call','set') else s for s in W]
        if style.startswith('all'): W=[('loop',W)]
        F['f']=(Y3,W); names=SAME[same]; out=[]
        for c in(0,1):
            M={'x':[2,None],'y':[2,ini],'z':[2,None]}; run([('call','f',list(names))],{k:k for k in 'xyz'},M,c,F); out.append(M[who][0])
        yield (a,x,r,w,same,f'y to {ini}',style,f'the number of {who}'),(F,W,names,ini,style,who),out
def source(p):
    F,W,names,ini,style,who=p; t='struct N { k: u8, next: Option<ptr<N>> }\n'; used=text(F['f'][1])+text(F['far'][1])
    for n in('put','putl','far','set','via','f'):
        if n not in F: continue
        if n=='f' and style.endswith('the entry') or n in('putl','far') and n+'(' not in text(F['f'][1]): continue
        P,B=F[n]; t+=f'fn {n}({", ".join(a+": ptr<N>" for a in P)}, c: bool, {DOM}) -> unit {{ {arm(B,[0])} }}\n'
    E=lambda n:f'let e_{n} = loan_exclusive_read(dd) {{ |t| destroy({n}, t) }}; deallocate(m{n}, erase_slot<N>(e_{n})); '
    t+='export(c) fn go(c: bool) -> u8 { let dd = lifetime_domain(); '
    for i,n in enumerate('xzy'): t+=f'let g{n} = match try_allocate_one<N>() {{ None => {{ {"".join(E(m) for m in "xz"[:i])}finalize_domain(dd); return u8(99); }}, Some(g) => {{ g }}, }}; let OneBacking {{ allocation: m{n}, raw: r{n} }} = g{n}; let i{n} = into_slot<N>(r{n}); let {n} = loan_read(dd) {{ |s| initialize(i{n}, N {{ k: u8(2), next: {f"Option<ptr<N>>::Some({ini})" if n=="y" and ini else "Option<ptr<N>>::None"} }}, s) }}; '
    if style.endswith('the entry'):
        m=dict(zip(Y3,names)); sub=lambda S:[tuple([s[0]]+[sub(a) if isinstance(a,list) and a and isinstance(a[0],tuple) else [m.get(b,b) for b in a] if isinstance(a,list) else (m.get(a,a) if s[0] not in('call',) else a) for a in s[1:]]) for s in S]
        t+=f'loan_read(dd) {{ |d| {arm(sub(W),[0])} }}; '
    else: t+=f'loan_read(dd) {{ |d| f({", ".join(names)}, c, d) }}; '
    return t+f'let v = loan_read(dd) {{ |d| let r_ = ref_from_ptr(read, {who}, d); read(r_@k) }}; let t_ = Array<u8,4>{{u8(20), u8(21), u8(22), u8(23)}}; let o = loan_read(t_) {{ |q| read(element(array_span(q), usize(v))) }}; '+''.join(E(n) for n in 'xzy')+'finalize_domain(dd); o }\n'
def one(x):
    n,p,v=x; t=source(p); ok=v==[2,2]; A=[]; r=''
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t)
        for c in C: q=subprocess.run([c,'--check',d+'/a.nl'],capture_output=True,text=True); A.append('accepted' if q.returncode==0 else (re.search(r'\[([A-Z0-9-]+)\]',q.stderr) or [0,f'?{q.returncode}'])[1])
        if RUN and ok and A[0]=='accepted' and (sum(map(ord,t))%RUN==0 or len(A)>1 and A[1]!='accepted'):
            q=subprocess.run([C[0],'--emit-c-library','l','a.nl'],cwd=d,capture_output=True,text=True)
            if q.returncode: r='no C'
            else:
                open(d+'/m.c','w').write('#include <stdio.h>\n#include "l.h"\nint main(void){printf("%d %d",(int)go(0),(int)go(1));return 0;}\n')
                q=subprocess.run('gcc -std=gnu17 -O1 -w -fsanitize=address,undefined -fno-sanitize-recover=all m.c l*.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True); r='ran' if q.stdout=='22 22' and not q.returncode else 'DIFFERS '+q.stdout+q.stderr[:80]
    return n,A,ok,r,None if ok and A[0]=='accepted' and r in('','ran') else t
if __name__=='__main__':
    O=dict(keep=None,every=1); A=sys.argv[1:]; O['from']=0
    styles=STYLES
    if '--loops' in A: A.remove('--loops'); styles=LOOPS
    if '--wrapped' in A: A.remove('--wrapped'); styles=WRAPPED
    for k in('keep','every','from'):
        if '--'+k in A: i=A.index('--'+k); O[k]=A[i+1]; del A[i:i+2]
    keep=O['keep']; keep and os.makedirs(keep,exist_ok=True)
    C=list(map(os.path.abspath,A)); RUN=int(os.environ.get('RUN','200')); X=[]
    with ThreadPoolExecutor(4) as P:
        it=programs(int(O['every']),int(O['from']),styles)
        while (B:=list(itertools.islice(it,4000))): X+=P.map(one,B)
    print('programs',len(X),'right',sum(x[2] for x in X)); T=lambda Z,m=6:'\n        '.join(' '.join(f'{a}:{b}' for a,b in collections.Counter(x[0][j] for x in Z).most_common(m)) for j in range(8))
    for i,c in enumerate(C):
        W=[x for x in X if not x[2] and x[1][i]=='accepted']; print(os.path.basename(c),'right',dict(collections.Counter(x[1][i] for x in X if x[2])),'| wrong',dict(collections.Counter(x[1][i] for x in X if not x[2])),'| WRONG ACCEPTED',len(W)); W and print('       ',T(W,10))
        if keep and W: open(f'{keep}/WRONG-{os.path.basename(c)}.nl','w').write(min(W,key=lambda x:len(x[4]))[4])
        if i:
            Z=[x for x in X if x[2] and x[1][i]=='accepted'!=x[1][0]]; print('    LOST against it',len(Z),'gained',sum(x[2] and x[1][0]=='accepted'!=x[1][i] for x in X)); Z and print('       ',T(Z)); keep and Z and open(f'{keep}/LOST.nl','w').write(Z[0][4])
        elif '-v' in sys.argv or keep:
            for k in {x[1][0] for x in X if x[2]}-{'accepted'}: Z=[x for x in X if x[2] and x[1][0]==k]; print('    right, refused',k,len(Z)); keep and open(f'{keep}/{k.strip("?")}.nl','w').write(Z[0][4])
    print('run',dict(collections.Counter(x[3] for x in X if x[3]).most_common(5)))
