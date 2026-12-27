exec(open('/tmp/p18/t8.py').read().split("for n,(D,g,b)")[0])
def hp(k,body,name='t'): return f'match try_heap_array<u8>(usize({k})) {{ None => {{ unit }}, Some(big) => {{ let {name} = Text {{ data: big, used: usize(0) }}; {body} end_text({name}); unit }}, }};'
TX='struct Text { data: HeapArray<u8>, used: usize }\nfn end_text(t: Text) -> unit { let Text { data, used } = t; release_heap(data) }\n'
LN=TX+'fn h(t: ref<read,Text>) -> usize { len(array_span(t@data)) }'
LN2=TX+'fn h(t: ref<read,Text>, q: usize) -> usize { if (q < len(array_span(t@data))) { usize(9) } else { usize(3) } }'
A={
'heap length':(LN,hp(3,'let r = loan_read(t) { |x| h(x) };'+IX),hp(9,'let r = loan_read(t) { |x| h(x) };'+IX)),
'heap length test':(LN2,hp(3,'let r = loan_read(t) { |x| h(x, usize(5)) };'+IX),hp(9,'let r = loan_read(t) { |x| h(x, usize(5)) };'+IX)),
'heap length order':(LN2,'if (n < usize(3)) { '+hp(3,'let r = loan_read(t) { |x| h(x, usize(5)) };'+IX)+' unit } else { unit };',hp(9,'let r = loan_read(t) { |x| h(x, usize(5)) };'+IX)),
'array of heap, span':('fn h(s: span<read,u8>) -> usize { len(s) }','match try_heap_array<u8>(usize(3)) { None => { unit }, Some(big) => { let r = loan_read(big) { |x| h(array_span(x)) };'+IX+' release_heap(big); unit }, };','match try_heap_array<u8>(usize(9)) { None => { unit }, Some(big) => { let r = loan_read(big) { |x| h(array_span(x)) };'+IX+' release_heap(big); unit }, };'),
'heap element':(TX+'fn h(t: ref<read,Text>) -> usize { if (usize(4) < len(array_span(t@data))) { store_nothing() } else { unit }; usize(3) }',hp(3,''),hp(9,'')),
}
del A['heap element']
if __name__=='__main__':
  for x in ('nl_final','nl_x'):
    ref={'nl_final':'nloff','nl_x':'nl_57'}[x]
    for n,(D,g,b) in A.items():
      R=[(run('/tmp/p18/'+ref,f(D,*q)),run('/tmp/p18/'+x,f(D,*q))) for q in Q(g,b)]
      print(x,n,[(a[0],c[0]) for a,c in R],R[0][0][1][11:110],'|',R[1][0][1][11:110])
