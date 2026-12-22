# parametric generator: N nodes in one domain, L links, doubly linked insert/remove
"""Parametric probes. usage: probes.py NEWLANGC REPO (writes every input to probes-out/)"""
import subprocess,re,sys
NL,REPO=sys.argv[1:3]
OUT='probes-out'
import os; os.makedirs(OUT,exist_ok=True)
def chk(t,name='x'):
    p=OUT+'/%s.nl'%name; open(p,'w').write(t)
    q=subprocess.run([NL,'--check',p],capture_output=True,text=True)
    if q.returncode: 
        l=q.stderr.strip().splitlines()[0]; return 'CHECK '+l.split('.nl:')[1][:150]
    q=subprocess.run([NL,p],capture_output=True,text=True)
    return 'NATIVE' if q.returncode==0 else 'C17 '+q.stderr.strip()[:160]
def prog(n,struct,init,body,helpers='',ty='Node',onedom=True):
    # body(level) placed after all allocated; cleanup generic
    ind='  '
    def clean(k):
        s=''
        for i in reversed(range(k)):
            s+=f'let e{i} = loan_exclusive_read(life) {{ |z| destroy(p{i}, z) }}; let f{i} = erase_slot<{ty}>(e{i}); deallocate(al{i}, f{i});\n'
        return s+'finalize_domain(life); unit'
    def lvl(i):
        if i==n: return body+'\n'+clean(n)
        none='unit' if i==0 else clean(i)
        dom='let life = lifetime_domain();\n' if i==0 else ''
        return f'''match try_allocate_one<{ty}>() {{ None => {{ {none} }}, Some(g{i}) => {{
{dom}let OneBacking {{ allocation, raw }} = g{i}; let al{i} = allocation; let v{i} = into_slot<{ty}>(raw);
let p{i} = loan_read(life) {{ |s| initialize(v{i}, {init(i)}, s) }};
{lvl(i+1)} }}, }}'''
    return f'{struct}\n{helpers}\nfn main() -> unit {{\n{lvl(0)}\n}}\n'
O='Option<ptr<Node>>'
def node(links,pay='payload: u8',pv='payload: u8(%d)'):
    return ('struct Node { '+', '.join(f'{l}: {O}' for l in links)+(', '+pay if pay else '')+' }',
      lambda i:'Node { '+', '.join(f'{l}: {O}::None' for l in links)+(', '+(pv%(i+1) if '%' in pv else pv) if pay else '')+' }')
def wr(p,f,v): return f'let _w{0} = loan_read(life) {{ |s| let w = ref_from_ptr(write, {p}, s); replace(w@{f}, {v}) }};\n'
def show(n,t): print(f'{n:58s}',chk(t,re.sub(r'\W+','_',n)).split('\n')[0][:150])
print('=== counts and shapes')
for links in (['next'],['next','prev'],['next','prev','child'],['a','b','c'],['a','b','c','d']):
    s,i=node(links)
    for n in (1,2,3,4,5,6): show(f'L{len(links)} {links} N{n} empty',prog(n,s,i,''))
s,i=node(['next'])
for pay,pv in (('payload: usize','payload: usize(3)'),('payload: bool','payload: true'),('p: u8, q: u8','p: u8(1), q: u8(2)'),('','')):
    s,i=node(['next'],pay,pv); show(f'L1 payload [{pay}] N2',prog(2,s,i,''))
# ordinary Copy heap, for reference
for st,iv,n in (('struct Node { p: u8, q: u8 }','Node { p: u8(1), q: u8(2) }','copy2'),('struct Node { p: usize, q: u8, r: bool }','Node { p: usize(1), q: u8(2), r: true }','copy3')):
    for k in (1,2,3,4,5,6): show(f'{n} N{k} empty',prog(k,st,lambda i:iv,''))
print('=== operations')
s,i=node(['next'])
R=lambda p,f:f'loan_read(life) {{ |s| let r = ref_from_ptr(read, {p}, s); read(r@{f}) }}'
W=lambda p,f,v:f'loan_read(life) {{ |s| let w = ref_from_ptr(write, {p}, s); replace(w@{f}, {v}) }}'
cases={
 'root whole read':'let x = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r) };',
 'payload read':f'let x = {R("p0","payload")};',
 'payload write':f'let x = {W("p0","payload","u8(9)")};',
 'link read':f'let x = {R("p0","next")};',
 'link write Some':f'let x = {W("p0","next",O+"::Some(p1)")};',
 'link write None':f'let x = {W("p0","next",O+"::None")};',
 'link write copied value':f'let x = {R("p0","next")}; let y = {W("p1","next","x")};',
 'write both, cyc':f'let x = {W("p0","next",O+"::Some(p1)")}; let y = {W("p1","next",O+"::Some(p0)")};',
 'match loaded, read in Some':f'let x = {W("p0","next",O+"::Some(p1)")}; let l = {R("p0","next")}; match l {{ None => {{ unit }}, Some(q) => {{ let z = {R("q","next")}; unit }}, }};',
 'match loaded, write in Some':f'let x = {W("p0","next",O+"::Some(p1)")}; let l = {R("p0","next")}; match l {{ None => {{ unit }}, Some(q) => {{ let z = {W("q","next",O+"::Some(p0)")}; unit }}, }};',
 'match loaded None, write in Some':f'let l = {R("p0","next")}; match l {{ None => {{ unit }}, Some(q) => {{ let z = {W("q","next",O+"::Some(p0)")}; unit }}, }};',
 'unlink then free order p1':f'let x = {W("p0","next",O+"::Some(p1)")}; let y = {W("p0","next",O+"::None")};',
}
for k,b in cases.items(): show('L1 N2 '+k,prog(2,s,i,b))
# helper
H={'fn ref<read,LifetimeDomain>+ptr':'fn h(p: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { unit }',
 'fn ptr<Node>':'fn h(p: ptr<Node>) -> unit { unit }',
 'fn Option<ptr>':f'fn h(p: {O}) -> unit {{ unit }}',
 'fn ref<write,Option<ptr>>':f'fn h(e: ref<write,{O}>, v: {O}) -> {O} {{ replace(e, v) }}',
 'fn ref<read,Node>':'fn h(e: ref<read,Node>) -> unit { unit }',
 'fn ref<read,Node> read next':f'fn h(e: ref<read,Node>) -> {O} {{ read(e@next) }}'}
for k,h in H.items(): show('L1 N2 unused '+k,prog(2,s,i,'',h))
print('--- ordinary Copy heap proxy')
i2=lambda k:'Node { p: u8(1), q: u8(2) }'; S2='struct Node { p: u8, q: u8 }'
c2={'whole read':cases['root whole read'],'field read':f'let x = {R("p0","p")};','field read q':f'let x = {R("p0","q")};','field write':f'let x = {W("p0","p","u8(9)")};','field write q':f'let x = {W("p1","q","u8(9)")};',
 'write both nodes + read':f'let x = {W("p1","q","u8(9)")}; let y = {W("p0","p","u8(3)")}; let z = {R("p0","p")}; assert(z == u8(3));',
 'ptr copy':f'let q = p0; let x = {R("q","p")};',
 'local Option<ptr> Some, match, read':f'let o = {O}::Some(p0); match o {{ None => {{ unit }}, Some(q) => {{ let z = {R("q","p")}; unit }}, }};',
 'free p1 early? write-in-if':f'let b = true; if b {{ let x = {W("p0","p","u8(9)")}; unit }} else {{ unit }};',
 'ptr if':f'let b = true; let q = if b {{ p0 }} else {{ p1 }}; let z = {R("q","p")};'}
for k,b in c2.items(): show('copy N2 '+k,prog(2,S2,i2,b))
H2={'ptr':'fn h(p: ptr<Node>) -> unit { unit }','ptr+domain':H['fn ref<read,LifetimeDomain>+ptr'],
 'ptr+domain read':'fn h(p: ptr<Node>, s: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, p, s); read(r@p) }',
 'ref<write,Node>':'fn h(p: ref<write,Node>) -> unit { let o = replace(p@p, u8(4)); unit }'}
for k,h in H2.items(): show('copy N2 unused fn '+k,prog(2,S2,i2,'',h))
show('copy N2 call ref<write,Node>',prog(2,S2,i2,'let u = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); h(w) };',H2['ref<write,Node>']))
for d,iv in (('struct Node { p: ptr<U>, q: u8 }\nstruct U { a: u8, b: u8 }',None),('sum M { N, S(u8) }\nstruct Node { m: M, q: u8 }','Node { m: M::N, q: u8(2) }'),('struct Node { m: Option<u8>, q: u8 }','Node { m: Option<u8>::None, q: u8(2) }')):
    show('field kinds: '+d.replace('\n',' ')[:44],prog(2,d,lambda k:iv,'') if iv else d+'\nfn main() -> unit { unit }\n')
print('=== branches')
s,i=node(['next'])
i2=lambda k:'Node { p: u8(1), q: u8(2) }'; S2='struct Node { p: u8, q: u8 }'
show('copy N2 write in one if arm',prog(2,S2,i2,f'let b = true; if (b) {{ let x = {W("p0","p","u8(9)")}; unit }} else {{ unit }};'))
show('copy N2 ptr if',prog(2,S2,i2,f'let b = true; let q = if (b) {{ p0 }} else {{ p1 }}; let z = {R("q","p")};'))
show('L1 N2 write in one if arm',prog(2,s,i,f'let b = true; if (b) {{ let x = {W("p0","next",O+"::None")}; unit }} else {{ unit }};'))
show('L1 N2 extract alloc helper void fn call',prog(2,s,i,'let k = one();','fn one() -> u8 { u8(1) }'))
# many reads in heap for C17 counting: recipe sensitivity from working fixture
print('=== native emitter: edits of two_heap_semantic.nl')
b=open(REPO+'/tests/fixtures/two_heap_semantic.nl').read()
show('base',b)
ob=b[b.index('let observed'):b.index('match observed')]
show('+ duplicate link read',b.replace(ob,ob+ob.replace('observed','again')))
show('+ unused let u8',b.replace(ob,'let k = u8(7);\n'+ob))
show('- remove tail reloan (Some => unit)',b.replace(b[b.index('loan_read(life_t) { |stable_t|\n                                let tail_r'):b.index('},\n                    };')],'unit\n'))
show('- drop unlink replace',b.replace(b[b.index('let old_some'):b.index('let empty_t')],''))
ob2=b[b.index('let empty_t'):b.index('let empty_h',b.index('let empty_t'))]; rest=b[b.index(ob2)+len(ob2):]; 
hh=rest[:rest.index('unit')]
show('free head before tail',b[:b.index(ob2)]+hh+ob2+rest[rest.index('unit'):])
show('swap finalize/deallocate (tail)',b.replace(ob2,ob2.replace('finalize_domain(life_t);\n','').rstrip()+'\nfinalize_domain(life_t);\n'))
s1=b.replace('let life_t = lifetime_domain();\n','').replace('finalize_domain(life_t);\n','').replace('life_t','life_h')
show('one shared Domain',s1)
print('=== unrelated declarations and order')
s,i=node(['next'])
i2=lambda k:'Node { p: u8(1), q: u8(2) }'; S2='struct Node { p: u8, q: u8 }'
# mutate: unrelated type enables payload read
pr=f'let x = {R("p0","payload")};'
show('L1 N2 payload read',prog(2,s,i,pr))
show('  + unrelated struct Extra{a:u8,b:u8}',prog(2,s+'\nstruct Extra { a: u8, b: u8 }',i,pr))
show('  + unrelated struct Extra{a:u8,b:u8,c:u8}',prog(2,s+'\nstruct Extra { a: u8, b: u8, c: u8 }',i,pr))
# spec 18.1c example types
sp='struct Node { next: Option<ptr<Node>>, previous: Option<ptr<Node>>, key: u8 }\n'
show('spec 18.1c Node only',sp+'fn main() -> unit { unit }\n')
# source-order of helper vs main for three links
t=open(REPO+'/tests/p1393/sources/P3-C-live-shared-tail-writer.nl').read()
show('3-link helper before main',t)
import re as _r
k=t.index('fn main'); h=t.index('fn '); show('3-link helper after main',t[:h]+t[k:]+'\n'+t[h:k])
# separate vs shared domains with Copy
def two(shared):
    return prog(2,S2,i2,'')
show('copy N2 shared Domain',two(1))
