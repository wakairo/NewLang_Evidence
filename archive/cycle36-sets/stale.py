#!/usr/bin/env python3
"""stale.py NEW [OLD...] [--keep DIR] -- a fact is known, something changes it, and the fact is used: where the change happens x what the fact is about x how it was known x what is used (#2703, cycle 36).
Three nodes under one Domain: y (k=2, next=x, o=Some(2)), x (k=2), z (k=9). What is used is an index into a table of 4. A small model runs c = 0, 1: right if no index is out of range."""
import collections,itertools,os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
DOM='d: ref<read,LifetimeDomain>'; PS='y: ptr<N>, x: ptr<N>, z: ptr<N>, c: bool, '+DOM; AS='y, x, z, c, d'
GET=lambda p,f:f'{{ let r_ = ref_from_ptr(read, {p}, d); read(r_@{f}) }}'
SET=lambda p,f,v:f'{{ let w_ = ref_from_ptr(write, {p}, d); store(w_@{f}, {v}) }}'
VIA=lambda f,use,none:f'{{ let l_ = {GET("y",f)}; match l_ {{ None => {{ {none} }}, Some(t_) => {{ {use} }}, }} }}'
# fact: (text that changes it to v, model of that, text that gives the index, model)
def s_k(s,v): s['y']=v
def s_n(s,v): s['n']='z' if v>3 else 'x'
def s_o(s,v): s['o']=None if v>3 else v
def s_t(s,v): s[s['n']]=v
def s_x(s,v): s['x']=v
FACT={'a number':(lambda v:SET('y','k',f'u8({v})'),s_k,GET('y','k'),lambda s:s['y']),
'a link':(lambda v:SET('y','next',f'Option<ptr<N>>::Some({"z" if v>3 else "x"})'),s_n,VIA('next',GET('t_','k'),'u8(0)'),lambda s:s[s['n']]),
'a tag':(lambda v:SET('y','o','Option<ptr<N>>::None' if v>3 else 'Option<ptr<N>>::Some(x)'),s_o,VIA('o','u8(2)','u8(9)'),lambda s:9 if s['o'] is None else 2),
'a number behind a link':(lambda v:VIA('next',SET('t_','k',f'u8({v})'),'unit'),s_t,GET('x','k'),lambda s:s['x']),
'a number, seen through a link':(lambda v:SET('x','k',f'u8({v})'),s_x,VIA('next',GET('t_','k'),'u8(0)'),lambda s:s[s['n']])}
PUTF=f'fn put(t: ptr<N>, c: bool, {DOM}) -> unit {{ {SET("t","k","u8(9)")} }}\n'
TOUCH='let h_ = '+VIA('next',GET('t_','k'),'u8(0)')+'; '
def after(s): s[s['n']]=9
# a link is changed, and then the end of it is written, by a function or here: when is the node at the end reached for the first time?
AFTER={}
for when in('after','before','on the way'):
    for how,w in(('a function writes','put(t_, c, d)'),('written here',SET('t_','k','u8(9)'))):
        n=f'the node behind a changed link, reached first {when}, {how}'
        FACT[n]=((lambda v,when=when:('{ '+TOUCH if when=='on the way' else '')+SET('y','next',f'Option<ptr<N>>::Some({"z" if v>3 else "x"})')+(' }' if when=='on the way' else '')),s_n,GET('x','k'),lambda s:s['x'])
        AFTER[n]=(TOUCH if when=='before' else '',VIA('next',w,'unit')+'; ')
# where: (functions, text, which changes happen for c: list of 'u' the change, 's' the small one)
def where(U):
    u,s=U
    F=lambda b:f'fn set({PS}) -> unit {{ {b} }}\n'; call='set(y, x, z, c, d); '
    L=lambda b:f'let n_ = if (c) {{ u8(1) }} else {{ u8(0) }}; let q_ = loop (i = u8(0)) {{ if (i < n_) {{ {b} continue(i + u8(1)); }} else {{ break i; }} }}; '
    return {'nowhere':('','',lambda c:''),'here':('',u+'; ',lambda c:'u'),'in an arm':('',f'if (c) {{ {u} }} else {{ unit }}; ',lambda c:'u'*c),'in each arm, another':('',f'if (c) {{ {u} }} else {{ {s} }}; ',lambda c:'u' if c else 's'),
    'in an arm of a match':('',f'let m_ = if (c) {{ Option<u8>::Some(u8(1)) }} else {{ Option<u8>::None }}; match m_ {{ None => {{ unit }}, Some(g_) => {{ {u} }}, }}; ',lambda c:'u'*c),
    'in a loop':('',L(u+';'),lambda c:'u'*c),'in a function':(F(u),call,lambda c:'u'),'in an arm of a function':(F(f'if (c) {{ {u} }} else {{ unit }}'),call,lambda c:'u'*c),
    'in a function that left before':(F(f'if (!c) {{ return unit; }} else {{ unit }}; {u}'),call,lambda c:'u'*c),'in a function that leaves after':(F(f'if (c) {{ {u}; return unit; }} else {{ unit }}; unit'),call,lambda c:'u'*c),
    'in a function that leaves after, or another':(F(f'if (c) {{ {u}; return unit; }} else {{ unit }}; {s}'),call,lambda c:'u' if c else 's'),
    'in a loop of a function':(F(L(u+';')+'unit'),call,lambda c:'u'*c),'in a function in a loop':(F(u),L(call),lambda c:'u'*c),'two functions deep':(F(f'if (c) {{ {u} }} else {{ unit }}')+f'fn up({PS}) -> unit {{ set({AS}); unit }}\n','up(y, x, z, c, d); ',lambda c:'u'*c),
    'in a condition':(F(u).replace('fn set','fn sets').replace('-> unit','-> bool').replace(u+' }',u+'; c }'),'let b_ = if (sets(y, x, z, c, d)) { u8(1) } else { u8(0) }; ',lambda c:'u'),
    'in a function, then back':(F(u)+F(s).replace('fn set','fn back'),call+'back(y, x, z, c, d); ',lambda c:'us'),'in an arm, back in an arm':('',f'if (c) {{ {u} }} else {{ unit }}; if (c) {{ {s} }} else {{ unit }}; ',lambda c:'us'*c)}
KNOWN=('from the start','asked before','asked before, kept','asked after','asked before and after'); USE=('read again','kept from before','in the next lap')
def programs():
    for (fn,(up,do,get,see)),known,use,v,style in itertools.product(FACT.items(),KNOWN,USE,(9,1),('in the entry','in a function of its own')):
        if known=='asked before, kept' and use!='kept from before' or known=='asked before' and use=='kept from before' and style=='': continue
        first,then=AFTER.get(fn,('',''))
        for wn,(F,text,hap) in where((up(v),up(1))).items():
            text=first+text+then; F=(PUTF if 'put(' in then else '')+F
            tab=lambda e:f'{{ let t_ = Array<u8,4>{{u8(20), u8(21), u8(22), u8(23)}}; loan_read(t_) {{ |q| read(element(array_span(q), usize({e}))) }} }}'
            ask=lambda e,b:f'if ({e} < u8(4)) {{ {b} }} else {{ u8(50) }}'
            def sim(c):
                s=dict(y=2,x=2,z=9,n='x',o=2); g=lambda:see(s); ch=lambda:[do(s,v if h=='u' else 1) for h in hap(c)]+([after(s)] if then else [])
                if use=='in the next lap':
                    for lap in(0,1):
                        if known.startswith('asked before'):
                            if lap==0 and g()>3: return 50
                        if known in('asked after','asked before and after') and g()>3: return 50
                        if g()>3: return None
                        r=20+g(); ch()
                    return r
                old=g()
                if known.startswith('asked before') and g()>3: return 50
                ch(); i=old if use=='kept from before' else g()
                if known in('asked after','asked before and after') and i>3: return 50
                return 20+i if i<4 else None
            if use=='in the next lap':
                if 'let n_' in text or 'let m_' in text or 'let b_' in text: pass
                one=f'let k_ = {get}; let e_ = {tab("k_")}; '
                if known in('asked after','asked before and after'): one=f'let k_ = {get}; if (k_ < u8(4)) {{ unit }} else {{ break u8(50); }}; let e_ = {tab("k_")}; '
                b=f'let a_ = loop (j = u8(0), h = u8(0)) {{ if (j < u8(2)) {{ {one}{text}continue(j + u8(1), e_); }} else {{ break h; }} }}; a_'
                if known.startswith('asked before'): b=ask(get,b)
            else:
                tail=f'let k2 = {get}; ' if use=='read again' else 'let k2 = k1; '
                tail+=ask('k2',tab('k2')) if known in('asked after','asked before and after') else tab('k2')
                b=f'let k1 = {get}; '+(ask('k1',text+tail) if known.startswith('asked before') else text+tail)
            H='struct N { k: u8, next: Option<ptr<N>>, o: Option<ptr<N>> }\n'+F
            E=lambda n:f'let e{n} = loan_exclusive_read(dd) {{ |t| destroy({n}, t) }}; deallocate(m{n}, erase_slot<N>(e{n})); '; t='let dd = lifetime_domain(); '
            for i,(n,k) in enumerate((('x',2),('z',9),('y',2))):
                t+=f'let g{n} = match try_allocate_one<N>() {{ None => {{ {"".join(E(m) for m in "xz"[:i])}finalize_domain(dd); return u8(99); }}, Some(g) => {{ g }}, }}; let OneBacking {{ allocation: m{n}, raw: r{n} }} = g{n}; let i{n} = into_slot<N>(r{n}); let {n} = loan_read(dd) {{ |s| initialize(i{n}, N {{ k: u8({k}), next: {"Option<ptr<N>>::Some(x)" if n=="y" else "Option<ptr<N>>::None"}, o: {"Option<ptr<N>>::Some(x)" if n=="y" else "Option<ptr<N>>::None"} }}, s) }}; '
            if style=='in the entry': t+=f'let v = loan_read(dd) {{ |d| {b} }}; '
            else: H+=f'fn work({PS}) -> u8 {{ {b} }}\n'; t+='let v = loan_read(dd) { |d| work(y, x, z, c, d) }; '
            w=[sim(c) for c in(0,1)]; yield (fn,wn,known,use,'to a big one' if v>3 else 'to a small one',style),H+'export(c) fn go(c: bool) -> u8 { '+t+''.join(E(n) for n in 'xzy')+'finalize_domain(dd); v }\n',None if None in w else w
def one(x):
    n,t,v=x; A=[]; run=''
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t)
        for i,c in enumerate(C): q=subprocess.run([c,'--check',d+'/a.nl'],capture_output=True,text=True); A.append('accepted' if q.returncode==0 else (re.search(r'\[([A-Z0-9-]+)\]',q.stderr) or [0,f'?{q.returncode}'])[1])
        if v and A[0]=='accepted' and (sum(map(ord,t))%RUN==0 or len(A)>1 and A[1]!='accepted'):
            q=subprocess.run([C[0],'--emit-c-library','l','a.nl'],cwd=d,capture_output=True,text=True)
            if q.returncode: run='no C'
            else:
                open(d+'/m.c','w').write('#include <stdio.h>\n#include "l.h"\nint main(void){printf("%d %d",(int)go(0),(int)go(1));return 0;}\n')
                q=subprocess.run('gcc -std=gnu17 -O1 -w -fsanitize=address,undefined -fno-sanitize-recover=all m.c l*.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True); run='ran' if q.stdout.split()==list(map(str,v)) and not q.returncode else 'DIFFERS '+q.stdout+str(v)+q.stderr[:80]
    return n,A,v is not None,run,t
if __name__=='__main__':
    keep=None; A=sys.argv[1:]
    if '--keep' in A: i=A.index('--keep'); keep=A[i+1]; del A[i:i+2]; os.makedirs(keep,exist_ok=True)
    C=list(map(os.path.abspath,A)); RUN=int(os.environ.get('RUN','10')); X=list(ThreadPoolExecutor(4).map(one,list(programs())[::int(os.environ.get('EVERY','1'))])); print('programs',len(X),'right',sum(x[2] for x in X))
    T=lambda Z:' | '.join(' '.join(f'{a}:{b}' for a,b in collections.Counter(x[0][j] for x in Z).most_common(20)) for j in range(6))
    for i,c in enumerate(C):
        W=[x for x in X if not x[2] and x[1][i]=='accepted']; print(os.path.basename(c),'right',dict(collections.Counter(x[1][i] for x in X if x[2])),'| wrong',dict(collections.Counter(x[1][i] for x in X if not x[2])),'| WRONG ACCEPTED',len(W)); W and print('   ',T(W))
        if i: print('    LOST against it',sum(x[2] and x[1][i]=='accepted'!=x[1][0] for x in X),'gained',sum(x[2] and x[1][0]=='accepted'!=x[1][i] for x in X))
        if not i:
            for k in {x[1][0] for x in X if x[2]}-{'accepted'}: Z=[x for x in X if x[2] and x[1][0]==k]; print('    right, refused',k,len(Z),T(Z)); keep and open(f'{keep}/{k.strip("?")}.nl','w').write(min(Z,key=lambda x:len(x[4]))[4])
        if keep and W: open(f'{keep}/WRONG-{os.path.basename(c)}.nl','w').write(min(W,key=lambda x:len(x[4]))[4])
    for x in [x for x in X if x[3] and x[3]!='ran'][:3]: print('   ',x[3],x[0]); keep and open(f'{keep}/run.nl','w').write(x[4])
    for x in [x for x in X if x[2] and 'accepted' in x[1][1:2] and x[1][0]!='accepted'][:3]: print('    LOST',x[1][0],x[0]); keep and open(f'{keep}/lost.nl','w').write(x[4])
    print('run',dict(collections.Counter(x[3] for x in X if x[3]).most_common(5)))
