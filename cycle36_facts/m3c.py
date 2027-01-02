import subprocess,collections,sys
S='''struct N { k: u8, next: Option<ptr<N>> }
'''
P='p: ptr<N>, q: ptr<N>, c: bool, e: bool, s: ref<read,LifetimeDomain>'; A='p, q, c, e, s'
O='Option<ptr<N>>'
W='{ let w = ref_from_ptr(write, q, s); let o = replace(w@next, %s::Some(p)); unit }; '%O
FOL='match { let r = ref_from_ptr(read, q, s); read(r@next) } { None => { u8(0) }, Some(t) => { let r = ref_from_ptr(read, t, s); read(r@k) }, }'
# caller: a.k=1 (table ok), b.k=200; q=d -> next starts at b (200), f may store a. Result used as an index of 4.
def go(call):
    def al(n,k,l,inner): return f'match try_allocate_one<N>() {{ None => {{ {CL} u8(0) }}, Some(g{n}) => {{ let OneBacking {{ allocation: m{n}, raw: w{n} }} = g{n}; let e{n} = into_slot<N>(w{n}); let {n} = loan_read(dm) {{ |s| initialize(e{n}, N {{ k: u8({k}), next: {l} }}, s) }}; '+inner+' }, }'
    global CL
    fr=lambda n:f'let z{n} = loan_exclusive_read(dm) {{ |x| destroy({n}, x) }}; deallocate(m{n}, erase_slot<N>(z{n})); '
    body=f'let k = loan_read(dm) {{ |s| {call}; {FOL.replace("q","d",1)} }}; let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let u = loan_read(t) {{ |z| read(element(array_span(z), usize(k))) }}; '+fr('a')+fr('b')+fr('d')+'u'
    CL=fr('a')+fr('b'); x=al('d',2,f'{O}::Some(b)',body); CL=fr('a'); x=al('b',200,f'{O}::None',x); CL=''; x=al('a',1,f'{O}::None',x)
    return f'export(c) fn go(c: bool, e: bool) -> u8 {{ let dm = lifetime_domain(); let out = {x}; finalize_domain(dm); out }}\nfn main() -> unit {{ unit }}\n'
X={}
for rn,(T,R) in {'unit':('unit','unit'),'link':(O,f'{O}::None'),'ptr':('ptr<N>','q')}.items():
  bodies={'return first':f'if (c) {{ return {R}; }} else {{ unit }}; {W}{R}','return in else':f'if (c) {{ unit }} else {{ return {R}; }}; {W}{R}','arm':f'if (c) {{ {W}unit }} else {{ unit }}; {R}',
   'loop break':f'loop (i = usize(0)) {{ if (c) {{ break unit; }} else {{ unit }}; {W}break unit; }}; {R}','loop rounds':f'loop (i = usize(0)) {{ if (c) {{ break unit; }} else {{ unit }}; {W}continue(i); }}; {R}',
   'loop zero':f'loop (i = u8(0)) {{ if (i < (if (c) {{ u8(1) }} else {{ u8(0) }})) {{ {W}continue(i + u8(1)); }} else {{ break unit; }} }}; {R}',
   'always':f'{W}{R}'}
  for bn,b in bodies.items():
    g=f'fn g({P}) -> {T} {{ {b} }}\n'
    X[f'{rn}/{bn}/g']=S+(g+go('g(a, d, c, e, s)') if rn=='unit' else g+go('let h = g(a, d, c, e, s)'))
    X[f'{rn}/{bn}/f']=S+g+f'fn f({P}) -> unit {{ let h = g({A}); unit }}\n'+go('f(a, d, c, e, s)')
    X[f'{rn}/{bn}/f read first']=S+g+f'fn f({P}) -> unit {{ {{ let y = ref_from_ptr(read, q, s); let j = read(y@k); unit }}; let h = g({A}); unit }}\n'+go('f(a, d, c, e, s)')
# node and link
ND='{ let w = ref_from_ptr(write, q, s); store(w, N { k: u8(5), next: %s::%s }) }; '
LK='{ let w = ref_from_ptr(write, q, s); store(w@next, %s::%s) }; '
import itertools
for (x,y) in itertools.product(('Some(p)','None'),repeat=2):
  n=ND%(O,x); l=LK%(O,y)
  for bn,b in {'node,link':n+l,'link,node':l+n,'c? node:link':f'if (c) {{ {n}unit }} else {{ {l}unit }}; ','node,c?link':n+f'if (c) {{ {l}unit }} else {{ unit }}; ','link,c?node':l+f'if (c) {{ {n}unit }} else {{ unit }}; ','c?node,c?link':f'if (c) {{ {n}unit }} else {{ unit }}; if (e) {{ {l}unit }} else {{ unit }}; '}.items():
    X[f'two/{bn}/{x}/{y}']=S+f'fn g({P}) -> unit {{ {b}unit }}\n'+go('g(a, d, c, e, s)')
B=['/tmp/v36/st','/tmp/v36/stb']+['/tmp/v36/m3/'+m for m in ('body','loop','alone','body_log','loop_log','alone_log')]
if __name__=='__main__':
  for n,t in X.items():
    r=[subprocess.run([b,'--check','/dev/stdin'],input=t,capture_output=True,text=True) for b in B]
    print(f'{n:34}',[x.returncode for x in r],[i for i in range(5,8) if 'HIT' in r[i].stderr], r[0].stderr.split('\n')[0][20:120] if r[0].returncode else '')
