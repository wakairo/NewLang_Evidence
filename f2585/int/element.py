import subprocess,sys
exec(open(''+__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/hand.py').read().split('# 追加の手書き')[0]+'\n')
P='struct T { data: HeapArray<usize>, used: usize }\nfn rep(t: ref<write,T>, n: usize) -> unit { match try_heap_array<usize>(n) { None => { unit }, Some(h) => { release_heap(replace(t@data, h)); unit }, } }\n'
IN='match try_heap_array<usize>(usize(8)) { None => { unit }, Some(h) => { release_heap(replace(t@data, h)); unit }, };'
S='array_span(t@data)'
C={}
for nm,rp in(('呼出し','rep(t, usize(8));'),('その場',IN),('片腕','if (n > usize(0)) { '+IN+' } else { unit };'),('くり返し','loop (i = usize(0)) { if (i < n) { '+IN+' continue(i + usize(1)); } else { break unit; } };')):
  for st in('','store(element(%s, usize(0)), usize(1));'%S,'if (n < len(%s)) { store(element(%s, n), usize(1)); unit } else { unit };'%(S,S)):
    for idx in('usize(1)','n'):
      C[nm+'/'+st[:22]+'/'+idx]=P+f'fn f(t: ref<write,T>, n: usize) -> usize {{ if (n < len({S}) && usize(1) < len({S})) {{ let a = read(element({S}, {idx})); if (a != usize(0)) {{ {rp} if (n < len({S}) && usize(1) < len({S})) {{ {st} let z = read(element({S}, {idx})); usize(9) / z }} else {{ usize(0) }} }} else {{ usize(0) }} }} else {{ usize(0) }} }}\nfn main() -> unit {{ unit }}\n'
for k in sys.argv[1:]:
    r=[]
    for n,t in C.items():
        open('m4.nl','w').write(t); q=subprocess.run([k,'--check','m4.nl'],capture_output=True,text=True)
        if q.returncode==0: r.append(n)
    print(k,len(C),'受理',r, q.stderr[:120])
