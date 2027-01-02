#!/usr/bin/env python3
"""twotag.py NEW [OLD...] -- owners that two tags of one sum carry, and roots that a function makes again from the one it received (#2596, work ahead of cycle 36).
Every combination; right or wrong is decided by how the program is put together (one change to a right one). Accepted right ones run under ASan for c = 0, 1 and for
each failing allocation, and the value is compared."""
import collections,itertools,os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
HEAD='struct Node { a: usize, b: usize }\nstruct Hold { at: ptr<Node>, mem: Allocation, life: LifetimeDomain }\nsum Made { Got(Hold), No }\n'
OPEN=lambda h,i:f'let Hold {{ at: p{i}, mem: m{i}, life: l{i} }} = {h}; '
END=lambda i:f'let e{i} = loan_exclusive_read(l{i}) {{ |k| destroy(p{i}, k) }}; finalize_domain(l{i}); deallocate(m{i}, erase_slot<Node>(e{i})); '
GET=lambda i,f='a':f'loan_read(l{i}) {{ |s| let r = ref_from_ptr(read, p{i}, s); read(r@{f}) }}'
PUT=lambda i,v,f='a':f'loan_read(l{i}) {{ |s| let w = ref_from_ptr(write, p{i}, s); store(w@{f}, {v}) }}; '
TAB=lambda v,n:f'let t_ = Array<u8,{n}>{{{", ".join(f"u8({i+10})" for i in range(n))}}}; let o_ = loan_read(t_) {{ |q| usize(read(element(array_span(q), {v}))) }}; '
END_FN='fn end(h: Hold) -> unit { '+OPEN('h',0)+END(0)+'unit }\n'
MAKE=('fn make(v: usize) -> Made { match try_allocate_one<Node>() { None => { Made::No }, Some(g) => { let OneBacking { allocation, raw } = g; let m = allocation; let e = into_slot<Node>(raw); let d = lifetime_domain(); '
      'let p = loan_read(d) { |s| initialize(e, Node { a: v, b: usize(1) }, s) }; Made::Got(Hold { at: p, mem: m, life: d }) }, } }\n')
def caller(body): # two owners x (a=2) and y (a=5)
    return 'export(c) fn go(c: bool) -> usize { match make(usize(2)) { No => { usize(99) }, Got(x) => { match make(usize(5)) { No => { end(x); usize(98) }, Got(y) => { '+body+' }, } }, } }\n'
def tags():
    for third,where,use,how in itertools.product(('two tags','a third, never made'),('here','function','both given'),('read','write','end only','table'),('match','arms to one','hand on')):
        for bad in(None,'forget One','forget Other','twice','old ptr','table','the one left is used'):
            S='sum Two { One(Hold), Other(Hold)'+(', Nothing' if third!='two tags' else '')+' }\n'; no='Nothing => { return usize(97); }, ' if third!='two tags' else ''
            if bad=='table' and use!='table': continue
            if where=='both given': mk='if (c) { Two::One(a) } else { Two::Other(a) }'; rest='end(b); '; val=(2,2)
            else: mk='if (c) { end(b); Two::One(a) } else { end(a); Two::Other(b) }'; rest=''; val=(5,2)
            if bad=='the one left is used':
                if where=='both given': continue
                mk=mk.replace('end(a); ','end(a); let z_ = '+'{ '+OPEN('a',7)+'let v7 = '+GET(7)+'; '+END(7)+'v7 }; ')
            if where=='function': f=f'fn choose(a: Hold, b: Hold, c: bool) -> Two {{ {mk} }}\n'; b='let t = choose(x, y, c); '
            else: f=''; b='let a = x; let b = y; '+rest+f'let t = {mk}; '
            old=''
            if bad=='old ptr':     # the value of the ptr taken before, used after the end
                old=f' let q_ = loan_read(l1) {{ |s| let r = ref_from_ptr(read, p1, s); read(r@a) }};'
            def arm(i,plus,lost,twice):
                w=OPEN('h',i)+(PUT(i,f'usize({plus})') if use=='write' else '')+f'let v{i} = '+(GET(i) if use!='end only' else 'usize(0)')+'; '
                if use=='table': n=(6 if bad!='table' else 2 if where=='both given' else 4); w+=TAB(f'v{i}',n).replace('o_',f'o{i}').replace('t_',f't{i}'); w=w.replace(f'let o{i} = ',f'let o{i} = ')
                w+=(END(i) if not lost else '')+(f'let z{i} = loan_exclusive_read(l{i}) {{ |k| destroy(p{i}, k) }}; ' if twice else '')
                if bad=='old ptr' and i==1: w+=old
                return w+(f'o{i}' if use=='table' else f'v{i} + usize({plus})' if use!='end only' else f'usize({plus})')
            lo,lt=bad=='forget One',bad=='forget Other'
            if use in('read','write'): cv=lambda i:''
            m=lambda t:f'match {t} {{ {no.replace('return usize(97);','usize(97)')}One(h) => {{ {arm(1,10,lo,bad=="twice")} }}, Other(h) => {{ {arm(2,20,lt,False)} }}, }}'
            if how=='match': b+=m('t')
            elif how=='hand on': f+='fn same(t: Two) -> Two { t }\n'; b+='let u = same(t); '+m('u')
            else:
                if bad in('forget One','forget Other','twice','old ptr'): 
                    b+='let h = match t { '+no+'One(k) => { k }, Other(k) => { k }, }; '+arm(1,10,bad.startswith('forget'),bad=='twice')
                else: b+='let h = match t { '+no+'One(k) => { k }, Other(k) => { k }, }; '+arm(1,10,False,False)
            w=[]
            for c in(0,1):
                v=val[c]; one=c or how=='arms to one'; plus=10 if one else 20
                w.append(10+v if use=='table' else plus if use=='end only' else 2*plus if use=='write' else v+plus)
            yield f'tags/{third}/{where}/{use}/{how}/{bad or "right"}',HEAD+S+END_FN+MAKE+f+caller(b),None if bad else w
def again():
    for form,dom,after,place in itertools.product(('whole','parts'),('same Domain','new Domain'),('nothing','read','write, read','table','two rounds'),('plain','arm','loop')):
        for bad in(None,'old ptr','old Domain','trusts the old value','forget','new ptr after the end','wrong memory'):
            if bad=='old Domain' and dom=='same Domain': continue
            if bad=='trusts the old value' and after!='table': continue
            def once(i,j,v): # root i becomes root j
                t=f'let v{j}_ = {GET(i)}; let e{j}_ = loan_exclusive_read(l{i}) {{ |k| destroy(p{i}, k) }}; '
                t+=(f'let l{j} = l{i}; ' if dom=='same Domain' else f'finalize_domain(l{i}); let l{j} = lifetime_domain(); ')
                return t+f'let p{j} = loan_read(l{j}) {{ |s| initialize(e{j}_, Node {{ a: usize({v}), b: v{j}_ }}, s) }}; let m{j} = m{i}; '
            b=once(0,1,7); k=1
            if bad=='old ptr': b+='let bad_ = loan_read(l1) { |s| let r = ref_from_ptr(read, p0, s); read(r@a) }; '
            if bad=='old Domain': b+='let bad_ = loan_read(l0) { |s| let r = ref_from_ptr(read, p1, s); read(r@a) }; '
            a_=7
            if after=='read': b+=f'let g_ = {GET(1)}; '
            if after=='write, read': b+=PUT(1,'usize(3)')+f'let g_ = {GET(1)}; '; a_=3
            if after=='table': b+=f'let g_ = {GET(1)}; '+TAB('g_',8 if bad!='trusts the old value' else 6)
            if after=='two rounds': b+=once(1,2,4); k=2; a_=4
            mem=f'm{k}'
            if bad=='new ptr after the end': b+=f'let n_ = loan_exclusive_read(l{k}) {{ |q| destroy(p{k}, q) }}; '
            out='' if bad=='forget' else f'Hold {{ at: p{k}, mem: {mem}, life: l{k} }}'
            if bad=='forget': b+=f'let Hold {{ at: p9, mem: m9, life: l9 }} = other; Hold {{ at: p9, mem: m9, life: l9 }}'
            elif bad=='wrong memory': b+=f'let Hold {{ at: p9, mem: m9, life: l9 }} = other; end(Hold {{ at: p9, mem: {mem}, life: l9 }}); Hold {{ at: p{k}, mem: m9, life: l{k} }}'
            else: b+=f'end(other); {out}'
            core=(OPEN('h','0') if form=='whole' else '')+b; par='h: Hold' if form=='whole' else 'p0: ptr<Node>, m0: Allocation, l0: LifetimeDomain'
            give='h' if form=='whole' else 'Hold { at: p0, mem: m0, life: l0 }'; same=bad in('old ptr',)
            if place=='arm': core=f'if (c) {{ {core} }} else {{ end(other); {give} }}'
            if place=='loop':
                if form=='parts' or bad in('forget','wrong memory'): continue
                core='end(other); loop (o = h, i = usize(0)) { if (i < usize(2)) { '+OPEN('o','0')+b.replace('end(other); ','').replace(out,'') +f'continue({out}, i + usize(1)); }} else {{ break o; }} }}'
            f=f'fn redo({par}, other: Hold, c: bool) -> Hold {{ {core} }}\n'
            call='let g = redo(x, y, c); ' if form=='whole' else 'let Hold { at, mem, life } = x; let g = redo(at, mem, life, y, c); '
            w=[]
            for c in(0,1):
                done=place!='arm' or c; a=a_ if done else 2; old=2
                if done: old={'two rounds':7}.get(after,2)
                if done and place=='loop': old={'two rounds':7}.get(after,a_)
                w.append(a*10+(old if done else 1))
            yield f'again/{form}/{dom}/{after}/{place}/{bad or "right"}',HEAD+END_FN+MAKE+f+caller(call+OPEN('g',1)+f'let v1 = {GET(1)}; let u1 = {GET(1,"b")}; '+END(1)+'{ { v1 % usize(10) } * usize(10) } + { u1 % usize(10) }'),None if bad else w
MAIN='''#include <stdio.h>
#include <stdlib.h>
#include "l.h"
static int left; void *__real_malloc(size_t); void *__wrap_malloc(size_t n){ return left--==0?NULL:__real_malloc(n); } void *__real_aligned_alloc(size_t,size_t); void *__wrap_aligned_alloc(size_t a,size_t n){ return left--==0?NULL:__real_aligned_alloc(a,n); }
int main(void){int a,b; left=-1; a=(int)go(0); left=-1; b=(int)go(1); int k[2]; for(int i=0;i<2;i++){left=i;k[i]=(int)go(1);} printf("%d %d %d %d\\n",a,b,k[0],k[1]);return 0;}
'''
def one(x):
    n,t,want=x
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t); o=[]
        for v in V:
            q=subprocess.run([v,'--check',d+'/a.nl'],capture_output=True,text=True,timeout=60); m=re.search(r'\[([A-Z0-9-]+)\]:? ?(.*)',q.stderr); o.append('ok' if q.returncode==0 else m[1] if m else f'EXIT {q.returncode} {q.stderr[:90]}')
        ran=''
        if o[0]=='ok':
            q=subprocess.run([V[0],'--emit-c-library','l','a.nl'],cwd=d,capture_output=True,text=True)
            if q.returncode: ran='NO C '+q.stderr[:150]
            elif want:
                open(d+'/m.c','w').write(MAIN); q=subprocess.run('gcc -std=gnu17 -w -fsanitize=address,undefined -fno-sanitize-recover=all -Wl,--wrap=malloc,--wrap=aligned_alloc -I. m.c l.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True)
                ran='ran' if q.returncode==0 and q.stdout.split()==[str(z) for z in [*want,99,98]] else f'DIFFERS {q.stdout.strip()} model {want} {q.stderr[:200]}'
    return n,want,o,ran
if __name__=='__main__':
    P=[*tags(),*again()]
    if sys.argv[1]=='show': print(next(t for n,t,_ in P if n==sys.argv[2])); sys.exit()
    V=[os.path.abspath(v) for v in sys.argv[1:]]; X=list(ThreadPoolExecutor(4).map(one,P)); C=collections.Counter; g=lambda n:n.split('/')[0]
    print('programs',len(X),'right',C(g(x[0]) for x in X if x[1]),'wrong',C(g(x[0]) for x in X if not x[1]))
    for i,v in enumerate(V):
        print(os.path.basename(v),'right accepted',dict(C(g(x[0]) for x in X if x[1] and x[2][i]=='ok')),'| WRONG ACCEPTED',len(b:=[x[0] for x in X if not x[1] and x[2][i]=='ok']),b[:6])
        print('   right refused',C((g(x[0]),x[2][i]) for x in X if x[1] and x[2][i]!='ok').most_common(8)); print('   wrong refused',C((g(x[0]),x[0].split('/')[-1],x[2][i]) for x in X if not x[1] and x[2][i]!='ok').most_common(20))
    for i in range(1,len(V)): print('against',os.path.basename(V[i]),'LOST',[x[0] for x in X if x[1] and x[2][i]=='ok' and x[2][0]!='ok'][:5],'gained',sum(bool(x[1]) and x[2][i]!='ok' and x[2][0]=='ok' for x in X))
    print('run',C(x[3] for x in X).most_common(6))
