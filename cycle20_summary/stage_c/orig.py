import itertools,subprocess,sys,hashlib
from concurrent.futures import ThreadPoolExecutor
D='/home/user/w/d18/'
DECL='''struct Tok { kind: u32, other: u32 }
sum V { A(u32), B, }
struct H { data: HeapArray<u32>, n: usize }
struct Out { t: Tok, u: u32 }
sum P { X(Tok), Y(u32), N, }
fn hs(r: ref<write,H>) -> usize { let s = array_span(r@data); len(s) }
fn hr(r: ref<read,H>) -> usize { let s = array_span(r@data); len(s) }
fn getr(r: ref<read,u32>) -> u32 { read(r) }
fn putr(r: ref<write,u32>) -> unit { store(r, u32(3)) }
fn sp(s: span<read,u32>) -> usize { len(s) }
fn spw(s: span<write,u32>) -> usize { len(s) }
unchecked extern(c) fn cr(r: ref<read,u32>) -> unit;
unchecked extern(c) fn cw(r: ref<write,u32>) -> unit;
'''
V={'Tok':'Tok { kind: u32(1), other: u32(2) }','u32':'u32(5)','V':'A(u32(1))','Option<u32>':'Some(u32(1))','Array<u32,3>':'Array<u32,3>{u32(1),u32(2),u32(3)}'}
FIELD={'Tok':'t','u32':'u'}
OUT='Out { t: %s, u: %s }'%tuple(V[k] for k in FIELD)
V['H']='H { data: match try_heap_array<u32>(usize(3)) { None => { return unit; }, Some(h) => { h }, }, n: usize(3) }'
def scalar(x): return [f'read({x})',f'store({x}, u32(7))',f'replace({x}, u32(7))',f'addr({x})',f'ptr_from_ref({x})',f'getr({x})',f'putr({x})',
  f'unchecked cr({x})',f'unchecked cw({x})',f'swap({x}, {x})',f'{x}',f'let a = {x}; read(a)',
  f'loop (i = u32(0)) {{ if (i < u32(3)) {{ store({x}, i); continue(i + u32(1)); }} else {{ break unit; }} }}',f'loan_read_ptr({x}) {{ |z| read(z) }}']
def whole(x,T):
    return [f'read({x})',f'store({x}, {V[T]})',f'replace({x}, {V[T]})',f'ptr_from_ref({x})',f'addr({x})',f'{x}',f'swap({x}, {x})',
     f'let l = {V[T]}; store({x}, l)', f'let l = {V[T]}; loan_write(l) {{ |z| swap(z, {x}) }}', f'let l = {V[T]}; loan_write(l) {{ |z| store(z, read({x})) }}',f'take({x})',f'destroy(read({x}))']
def summ(x,cases): return [f'match {x} {{ {cases[0]} => {{ read(z); unit }}, {cases[1]} => {{ unit }}, }}',f'match {x} {{ {cases[0]} => {{ store(z, u32(3)); unit }}, {cases[1]} => {{ unit }}, }}',
  f'match {x} {{ {cases[0]} => {{ ptr_from_ref(z); unit }}, {cases[1]} => {{ unit }}, }}',f'match {x} {{ {cases[0]} => {{ putr(z); unit }}, {cases[1]} => {{ unit }}, }}',
  f'match read({x}) {{ {cases[0]} => {{ unit }}, {cases[1]} => {{ unit }}, }}']
def arr(x): return [f'let s = array_span({x}); '+b for b in ['len(s)','read(element(s, usize(1)))','store(element(s, usize(1)), u32(4))','ptr_from_ref(element(s, usize(1)))','sp(s)','spw(s)','subspan(s, usize(1), usize(1))','swap(element(s, usize(0)), element(s, usize(1)))',
   'copy_elements(subspan(s, usize(0), usize(1)), subspan(s, usize(1), usize(1)))','putr(element(s, usize(0)))','storage_len(s)','unchecked cr(element(s, usize(0)))','addr(s)']]
OPS={'u32':scalar('r'),'Tok':whole('r','Tok')+scalar('r@kind'),'V':whole('r','V')+summ('r',('A(z)','B')),'Option<u32>':whole('r','Option<u32>')+summ('r',('Some(z)','None')),
 'Array<u32,3>':whole('r','Array<u32,3>')+arr('r'),'H':scalar('r@n')+arr('r@data')+['hr(r)','hs(r)','read(r)','let d = array_span(r@data); let n = read(r@n); if (n < len(d)) { store(element(d, n), u32(1)) } else { unit }','loan_write(r) { |z| hs(z) }','swap(r, r)','let x = match try_heap_array<u32>(usize(1)) { None => { return unit; }, Some(h) => { h }, }; let y = replace(r@data, x); release_heap(y)']}
def origins(T,m):
    v=V[T]; L='loan_'+m
    yield 'local',f'let x = {v}; {L}(x) {{ |q| f(q) }}'+('; release_heap(x@data)' if T=='H' else '')
    if T in FIELD: yield 'field',f'let x = {OUT}; {L}(x) {{ |q| f(q@{FIELD[T]}) }}'
    yield 'elem',f'let x = Array<{T},2>{{{v},{v}}}; {L}(x) {{ |q| let t = array_span(q); f(element(t, usize(1))) }}'
    yield 'elemv',f'let x = Array<{T},2>{{{v},{v}}}; {L}(x) {{ |q| let t = array_span(q); if (i < len(t)) {{ f(element(t, i)); unit }} else {{ unit }} }}'
    if T in FIELD: yield 'elemf',f'let x = Array<Out,1>{{{OUT}}}; {L}(x) {{ |q| let t = array_span(q); let e = element(t, usize(0)); f(e@{FIELD[T]}) }}'
    yield 'heap',f'let x = match try_heap_array<{T}>(usize(2)) {{ None => {{ return unit; }}, Some(h) => {{ h }}, }}; {L}(x) {{ |q| let t = array_span(q); if (i < len(t)) {{ f(element(t, i)); unit }} else {{ unit }} }}; release_heap(x)'
    if T in('Tok','u32'):
        c={'Tok':'X','u32':'Y'}[T]; o=[k for k in'XY' if k!=c]
        yield 'payload',f'let x = {c}({v}); {L}(x) {{ |q| match q {{ {c}(y) => {{ f(y); unit }}, {o[0]}(y) => {{ unit }}, N => {{ unit }}, }} }}'
        yield 'opt',f'let x = Some({v}); {L}(x) {{ |q| match q {{ Some(y) => {{ f(y); unit }}, None => {{ unit }}, }} }}'
        yield 'elempay',f'let x = Array<P,1>{{{c}({v})}}; {L}(x) {{ |q| let t = array_span(q); match element(t, usize(0)) {{ {c}(y) => {{ f(y); unit }}, {o[0]}(y) => {{ unit }}, N => {{ unit }}, }} }}'
    yield 'param',f'PARAM f(p)'
    yield 'pspan',f'PSPAN if (i < len(p)) {{ f(element(p, i)); unit }} else {{ unit }}'
    yield 'two',f'let x = {v}; let y = {v}; {L}(x) {{ |q| f(q); f(q) }}; {L}(y) {{ |q| f(q) }}'
    yield 'after',f'let x = {v}; {L}(x) {{ |q| f(q) }}; let z = x; '+('release_heap(z@data)' if T=='H' else 'unit')
progs=[]
for T,ops in OPS.items():
    for m in('read','write'):
        for op in ops:
            for n,o in origins(T,m):
                ps='i: usize'
                if o.startswith('PARAM '): o=o[6:]; ps+=f', p: ref<{m},{T}>'
                if o.startswith('PSPAN '): o=o[6:]; ps+=f', p: span<{m},{T}>'
                progs.append((f'{T}/{m}/{op}/{n}',DECL+f'fn f(r: ref<{m},{T}>) -> unit {{ {op}; unit }}\nfn go({ps}) -> unit {{ {o}; unit }}\nfn main() -> unit {{ unit }}\n',
                   f'fn go({ps})'))
part,parts=int(sys.argv[1]),int(sys.argv[2]); bins=sys.argv[3:]
progs=progs[part::parts]
def run(p):
    f='/tmp/org/'+hashlib.md5(p[0].encode()).hexdigest()+'.nl'; open(f,'w').write(p[1])
    return [subprocess.run([D+b,'--check',f],capture_output=True) for b in bins],f
from collections import Counter
C=Counter(); why=Counter()
with ThreadPoolExecutor(4) as ex:
    for p,(r,f) in zip(progs,ex.map(run,progs)):
        c=tuple(x.returncode for x in r); C[c]+=1
        if c[0]:
            err=r[0].stderr.decode(); line=int(err.split(':')[1]) if ':' in err else 0
            why[(err.split('[')[1].split(']')[0] if '[' in err else err[:40])]+=1
        if len({x.returncode for x in r})>1 or len({x.stderr for x in r})>1: print(c,p[0],f,r[0].stderr.decode()[:160].split('/')[-1],'|',r[1].stderr.decode()[:160].split('/')[-1])
print(len(progs),C); print(why.most_common(25))
