#!/usr/bin/env python3
"""nevermade.py NEW [OLD...] -- a sum that carries an owner, and a tag that is never made (or is made, as the control), with a right or a wrong act in the arm of that tag (#2596, work ahead of cycle 36).
A wrong act in an arm that can run must be refused. In an arm that cannot run it is listed only. A right arm should pass in both. Accepted ones run under ASan; the value is compared."""
import collections,itertools,os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
import twotag as T
H2=T.HEAD+'struct Kin { at: ptr<Node>, mem: Allocation, life: LifetimeDomain, n: usize }\n'
# what the tag carries: type, how it is made out of y, pattern, names of the owner's parts, value of the arm
K={'nothing':('','','Odd',0,'usize(7)'),'a number':('(usize)','(usize(3))','Odd(v)',0,'v'),
 'the same owner':('(Hold)','(y)','Odd(h)','let Hold { at: p2, mem: m2, life: l2 } = h; ','OWN'),
 'another owner':('(Kin)','({ let Hold { at, mem, life } = y; Kin { at: at, mem: mem, life: life, n: usize(3) } })','Odd(h)','let Kin { at: p2, mem: m2, life: l2, n } = h; ','OWNN')}
ACT=('right','out of range','forget','twice','root of the other','ends before it reads')
def programs():
    for made,two,k,act,how,place in itertools.product((1,0),(0,1),K,ACT,('here','function'),('match','in a loop')):
        pay,mk,pat,parts,val=K[k]; own=parts!=0
        if act in('forget','twice','ends before it reads','root of the other') and not own or act=='out of range' and k=='nothing': continue
        pre=f'sum Two {{ One(Hold), {"Other(Hold), " if two else ""}Odd{pay} }}\n'
        odd=('end(y); ' if not own else '')+'Two::Odd'+mk; other='end(y); Two::One(x)'
        if two and not made: sel=f'if (c) {{ {other} }} else {{ end(x); Two::Other(y) }}'
        elif made: sel=f'if (c) {{ {other} }} else {{ end(x); {odd} }}'
        else: sel=f'{{ {other} }}' if how=='here' else other
        if how=='function': pre+=f'fn choose(x: Hold, y: Hold, c: bool) -> Two {{ {sel} }}\n'; b='let t = choose(x, y, c); '
        else: b=f'let t = {sel}; '
        one=T.OPEN('h',1)+f'let v1 = {T.GET(1)}; '+T.END(1)+'v1 + usize(10)'
        a=parts if own else ''; r=val
        if own:
            rd=f'let v = {T.GET(2)}; '; e=T.END(2)
            if act=='ends before it reads': a+=f'let e2 = loan_exclusive_read(l2) {{ |k| destroy(p2, k) }}; '+rd+'finalize_domain(l2); deallocate(m2, erase_slot<Node>(e2)); '
            elif act=='forget': a+=rd
            else: a+=rd+e+(f'let z = loan_exclusive_read(l2) {{ |k| destroy(p2, k) }}; ' if act=='twice' else '')
            r='v'
        if act=='root of the other': a=a.replace('ref_from_ptr(read, p2, s)','ref_from_ptr(read, p9, s)'); b='let Hold { at: p9, mem: m9, life: l9 } = x; let x = Hold { at: p9, mem: m9, life: l9 }; '+b
        if act=='out of range': a+=T.TAB(r,2 if r=='v' else 1); r='o_'
        m=f'match t {{ One(h) => {{ {one} }}, {"Other(h) => { "+T.OPEN("h",3)+"let v3 = "+T.GET(3)+"; "+T.END(3)+"v3 + usize(20) }, " if two else ""}{pat} => {{ {a}{r} }}, }}'
        if place=='in a loop': m=f'loop (i = usize(0), o = t, g = usize(0)) {{ if (i < usize(2)) {{ continue(i + usize(1), o, i); }} else {{ break {m.replace("match t","match o")}; }} }}'
        bad=act!='right'; n=f'{"made" if made else "never made"}/{"beside two owners" if two else "beside one"}/{k}/{act}/{how}/{place}'
        w=[{'nothing':7,'a number':3}.get(k,5) if made else 25 if two else 12,12]
        yield n,H2+pre+T.END_FN+T.MAKE+T.caller(b+m),None if bad and made else w,bad
if __name__=='__main__':
    P=[*programs()]
    if sys.argv[1]=='show': print(next(x[1] for x in P if x[0]==sys.argv[2])); sys.exit()
    T.V=V=[os.path.abspath(v) for v in sys.argv[1:]]; X=list(ThreadPoolExecutor(4).map(T.one,[p[:3] for p in P])); B={p[0]:p[3] for p in P}
    kind=lambda x:('made' if x[0].startswith('made') else 'never made')+(', wrong act' if B[x[0]] else ', right')
    print('programs',len(X),dict(collections.Counter(map(kind,X))))
    for i,v in enumerate(V):
        print(os.path.basename(v),'accepted',dict(collections.Counter(kind(x) for x in X if x[2][i]=='ok')),'| WRONG ACCEPTED',[x[0] for x in X if kind(x)=='made, wrong act' and x[2][i]=='ok'][:6])
        for k in('made, right','never made, right','made, wrong act'): print('   ',k,'refused',collections.Counter((x[0].split('/')[1:3].__str__(),*(x[0].split('/')[3:4] if 'wrong' in k else ()),x[2][i]) for x in X if kind(x)==k and x[2][i]!='ok').most_common(12))
        if i: print('    LOST (right)',[x[0] for x in X if not B[x[0]] and x[2][i]=='ok' and x[2][0]!='ok'],'lost, wrong act in an arm that cannot run',len([1 for x in X if kind(x)=='never made, wrong act' and x[2][i]=='ok' and x[2][0]!='ok']))
    print('run',collections.Counter(x[3] for x in X).most_common(5))
