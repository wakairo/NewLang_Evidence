# one aimed program for each place that writes down an effect. All are wrong: the number that is used has become 200.
import subprocess,sys; sys.path.insert(0,'/tmp/v36'); import m3c
TB='let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; let u = loan_read(t) { |z| read(element(array_span(z), usize(%s))) }; u'
def main(f,body): return f+f'export(c) fn go(i: usize) -> u8 {{ {body} }}\nfn main() -> unit {{ unit }}\n'
A4='Array<u8,4>'; X={}
ARR='let a = Array<u8,4> { u8(1), u8(1), u8(1), u8(1) }; '
RD='let k = loan_read(a) { |r| read(element(array_span(r), usize(0))) }; '
X['store to an element']=main(f'fn g(a: ref<write,{A4}>, i: usize) -> unit {{ if (i < usize(4)) {{ store(element(array_span(a), i), u8(200)) }} else {{ unit }} }}\n',ARR+'loan_write(a) { |w| g(w, i) }; '+RD+TB%'k')
X['swap, first']=main('fn g(a: ref<write,u8>, b: ref<write,u8>) -> unit { swap(a, b) }\n','let x = u8(1); let y = u8(200); loan_write(x) { |a| loan_write(y) { |b| g(a, b) } }; '+TB%'x')
X['swap, second']=main('fn g(a: ref<write,u8>, b: ref<write,u8>) -> unit { swap(a, b) }\n','let x = u8(200); let y = u8(1); loan_write(x) { |a| loan_write(y) { |b| g(a, b) } }; '+TB%'y')
X['copy_elements']=main(f'fn g(a: ref<write,{A4}>, b: ref<read,{A4}>) -> unit {{ copy_elements(array_span(a), array_span(b)) }}\n',ARR+'let b = Array<u8,4> { u8(200), u8(200), u8(200), u8(200) }; loan_write(a) { |w| loan_read(b) { |r| g(w, r) } }; '+RD+TB%'k')
X['copy_elements, span']=main('fn g(a: span<write,u8>, b: span<read,u8>) -> unit { if (len(a) == len(b)) { copy_elements(a, b) } else { unit } }\n',ARR+'let b = Array<u8,4> { u8(200), u8(200), u8(200), u8(200) }; loan_write(a) { |w| loan_read(b) { |r| g(array_span(w), array_span(r)) } }; '+RD+TB%'k')
X['C']=main('unchecked extern(c) fn outside(a: ref<write,u8>) -> unit;\nfn g(a: ref<write,u8>) -> unit { outside(a) }\n','let x = u8(1); loan_write(x) { |a| g(a) }; '+TB%'x')
X['C, aggregate']=main('struct Q { a: u8, b: u8 }\nunchecked extern(c) fn outside(a: ref<write,Q>) -> unit;\nfn g(a: ref<write,Q>) -> unit { outside(a) }\n','let x = Q { a: u8(1), b: u8(1) }; loan_write(x) { |a| g(a) }; let k = loan_read(x) { |r| read(r@a) }; '+TB%'k')
X['a call of a call']=main('fn h(a: ref<write,u8>) -> unit { store(a, u8(200)) }\nfn g(a: ref<write,u8>) -> unit { h(a) }\n','let x = u8(1); loan_write(x) { |a| g(a) }; '+TB%'x')
X['a call of a call, field']=main('struct Q { a: u8, b: u8 }\nfn h(a: ref<write,u8>) -> unit { store(a, u8(200)) }\nfn g(a: ref<write,Q>) -> unit { h(a@a) }\n','let x = Q { a: u8(1), b: u8(1) }; loan_write(x) { |a| g(a) }; let k = loan_read(x) { |r| read(r@a) }; '+TB%'k')
X['a recursion']=main('fn g(a: ref<write,u8>, n: u8) -> unit { if (n == u8(0)) { store(a, u8(200)) } else { g(a, n - u8(1)) } }\n','let x = u8(1); loan_write(x) { |a| g(a, u8(3)) }; '+TB%'x')
HP='struct Pile { data: HeapArray<u8>, used: usize }\nfn g(p: ref<write,Pile>, n: u8) -> unit { if (n == u8(0)) { match try_heap_array<u8>(usize(0)) { None => { unit }, Some(big) => { release_heap(replace(p@data, big)) }, } } else { g(p, n - u8(1)) } }\n'
HG=HP.replace('if (n == u8(0)) { ','').replace(' } else { g(p, n - u8(1)) } }',' }')
def heap(f): return main(f,'match try_heap_array<u8>(usize(8)) { None => { u8(0) }, Some(first) => { let q = Pile { data: first, used: usize(0) }; loan_write(q) { |w| g(w, u8(2)) }; let k = loan_read(q) { |r| read(element(array_span(r@data), usize(3))) }; let Pile { data, used } = q; release_heap(data); k }, }')
X['heap array']=heap(HG); X['heap array, recursion']=heap(HP)
N=m3c.S; P='p: ptr<N>, c: bool, e: bool, s: ref<read,LifetimeDomain>'
def node(f,call):
    o=m3c.go(call); i=o.index('let k = loan_read(dm)'); j=o.index('let t = Array')
    return N+f+o[:i]+f'loan_read(dm) {{ |s| {call} }}; let k = loan_read(dm) {{ |s| let r = ref_from_ptr(read, a, s); read(r@k) }}; '+o[j:]
H='fn h(p: ptr<N>, s: ref<read,LifetimeDomain>) -> unit { let w = ref_from_ptr(write, p, s); store(w@k, u8(200)) }\n'
X['behind a ptr']=node(H,'h(a, s)'); X['behind a ptr, a call of a call']=node(H+'fn g(p: ptr<N>, s: ref<read,LifetimeDomain>) -> unit { h(p, s) }\n','g(a, s)')
for rn,b in {'recursion':'if (n == u8(0)) { let w = ref_from_ptr(write, p, s); store(w@k, u8(200)) } else { g(p, n - u8(1), s) }',
 'recursion, both':'if (n == u8(0)) { h(p, s) } else { g(p, n - u8(1), s); g(p, n - u8(1), s) }','twice':'h(p, s); h(p, s)','in two arms':'if (n == u8(0)) { h(p, s) } else { h(p, s) }',
 'in a loop':'loop (i = u8(0)) { if (i < n) { h(p, s); continue(i + u8(1)); } else { break unit; } }'}.items():
    X['behind a ptr, '+rn]=node(H+'fn g(p: ptr<N>, n: u8, s: ref<read,LifetimeDomain>) -> unit { '+b+' }\nfn f(p: ptr<N>, n: u8, s: ref<read,LifetimeDomain>) -> unit { g(p, n, s) }\n','f(a, u8(2), s)')
Q='struct Q { a: u8, b: u8 }\n'
HP2='fn h(p: ptr<N>, s: ref<read,LifetimeDomain>) -> ptr<N> { let w = ref_from_ptr(write, p, s); store(w@k, u8(200)); p }\n'
X['behind a ptr, a second caller of a walked call']=node(HP2+''.join(f'fn f{i}(p: ptr<N>, s: ref<read,LifetimeDomain>) -> unit {{ let t = h(p, s); unit }}\n' for i in (1,2)),'f2(a, s)')
X['a second caller, both run']=node(HP2+''.join(f'fn f{i}(p: ptr<N>, s: ref<read,LifetimeDomain>) -> unit {{ let t = h(p, s); unit }}\n' for i in (1,2)),'f1(b, s); f2(a, s)')
for nm,R,ret in (('ref','Option<u8>','Option<u8>::None'),('number','u8','u8(3)'),('struct','Q','Q { a: u8(3), b: u8(3) }')):
  for call in ('let t = h(a); unit','let t = h(a); let v = h(a); unit'):
    X[f'a second caller, {nm}, '+str(call.count('h('))]=main(Q+f'fn h(a: ref<write,u8>) -> {R} {{ store(a, u8(200)); {ret} }}\n'+''.join(f'fn f{i}(a: ref<write,u8>) -> unit {{ {call} }}\n' for i in (1,2)),'let x = u8(1); loan_write(x) { |a| f2(a) }; '+TB%'x')
    X[f'a second caller, field, {nm}, '+str(call.count('h('))]=main(Q+f'fn h(a: ref<write,u8>) -> {R} {{ store(a, u8(200)); {ret} }}\n'+''.join(f'fn f{i}(a: ref<write,Q>) -> unit {{ {call.replace("h(a)","h(a@a)")} }}\n' for i in (1,2)),'let x = Q { a: u8(1), b: u8(1) }; loan_write(x) { |a| f2(a) }; let k = loan_read(x) { |r| read(r@a) }; '+TB%'k')
X['swap of structs']=main(Q+'fn g(a: ref<write,Q>, b: ref<write,Q>) -> unit { swap(a, b) }\n','let x = Q { a: u8(1), b: u8(1) }; let y = Q { a: u8(200), b: u8(1) }; loan_write(x) { |a| loan_write(y) { |b| g(a, b) } }; let k = loan_read(x) { |r| read(r@a) }; '+TB%'k')
X['swap of sums']=main('fn g(a: ref<write,Option<u8>>, b: ref<write,Option<u8>>) -> unit { swap(a, b) }\n','let x = Option<u8>::Some(u8(1)); let y = Option<u8>::Some(u8(200)); loan_write(x) { |a| loan_write(y) { |b| g(a, b) } }; let k = match x { None => { u8(0) }, Some(v) => { v }, }; '+TB%'k')
X['swap of sums, second']=main('fn g(a: ref<write,Option<u8>>, b: ref<write,Option<u8>>) -> unit { swap(a, b) }\n','let x = Option<u8>::Some(u8(200)); let y = Option<u8>::Some(u8(1)); loan_write(x) { |a| loan_write(y) { |b| g(a, b) } }; let k = match y { None => { u8(0) }, Some(v) => { v }, }; '+TB%'k')
X['swap behind ptrs']=node('fn g(p: ptr<N>, q: ptr<N>, s: ref<read,LifetimeDomain>) -> unit { swap(ref_from_ptr(write, p, s)@k, ref_from_ptr(write, q, s)@k) }\n','g(a, b, s)')
X['swap of nodes behind ptrs']=node('fn g(p: ptr<N>, q: ptr<N>, s: ref<read,LifetimeDomain>) -> unit { swap(ref_from_ptr(write, p, s), ref_from_ptr(write, q, s)) }\n','g(a, b, s)')
X['swap of nodes behind ptrs, second']=node('fn g(p: ptr<N>, q: ptr<N>, s: ref<read,LifetimeDomain>) -> unit { swap(ref_from_ptr(write, p, s), ref_from_ptr(write, q, s)) }\n','g(b, a, s)')
X['ends']=(lambda t:t.replace('let k = loan_read(dm)','loan_exclusive_read(dm) { |x| g(a, x) }; let k = loan_read(dm)'))(node('fn g(p: ptr<N>, x: ref<write,LifetimeDomain>) -> unit { let z = destroy(p, x); unit }\n','unit'))
if __name__=='__main__':
  import fam; S=[None]+fam.sites(fam.V['main']); 
  for n,t in X.items():
    R={v:[subprocess.run([f'/tmp/v36/um/x{v}{i}','--check','/dev/stdin'],input=t,capture_output=True,text=True) for i in range(len(S))] for v in('main','fa')}
    print(f'{n:32}',R['main'][0].returncode,R['main'][0].stderr.split('\n')[0][11:110]); print(' '*33,{v:[(S[i][0][:8]+str(S[i][2])) for i in range(1,len(S)) if r[i].returncode==0] for v,r in R.items()})
