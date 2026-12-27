exec(open('/tmp/p18/t13.py').read().split("del A[")[0])
GR=TX+'fn grow(t: ref<write,Text>, n: usize) -> bool { match try_heap_array<u8>(n) { None => { false }, Some(big) => { release_heap(replace(t@data, big)); true }, } }\nfn gg(t: ref<write,Text>) -> bool { grow(t, usize(1)) }\nfn sz(t: ref<read,Text>) -> usize { len(array_span(t@data)) / usize(1) }\n'
GR+='fn v2(t: ref<write,Text>) -> unit { %s }\n'
w=lambda b:hp(8,'loan_write(t) { |t| '+b+' unit };')
A={
'held span':(GR%'unit',w('let ok = gg(t); let ok2 = gg(t);'),w('let s = array_span(t@data); let ok = gg(t); let n = len(s);')),
'held span, after a good call':(GR%'unit',w('let ok = gg(t); let ok2 = gg(t);'),w('let ok = gg(t); let s = array_span(t@data); let ok2 = gg(t); let n = len(s);')),
'held element':(GR%'unit',w('let ok = gg(t);'),w('if (usize(1) < len(array_span(t@data))) { let e = element(array_span(t@data), usize(1)); let ok = gg(t); store(e, u8(1)); } else { unit };')),
'conditional':(TX+'fn gg(t: ref<write,Text>, b: bool) -> unit { if (b) { match try_heap_array<u8>(usize(2)) { None => { unit }, Some(big) => { release_heap(replace(t@data, big)); } } } else { unit } }',w('gg(t, false); gg(t, true);'),w('gg(t, false); let s = array_span(t@data); gg(t, true); let n = len(s);')),
'conditional, false held':(TX+'fn gg(t: ref<write,Text>, b: bool) -> unit { if (b) { match try_heap_array<u8>(usize(2)) { None => { unit }, Some(big) => { release_heap(replace(t@data, big)); } } } else { unit } }',w('gg(t, false); gg(t, false);'),w('let s = array_span(t@data); gg(t, n < usize(3)); let k = len(s);')),
'old length':(GR%'unit',w('if (usize(1) < len(array_span(t@data))) { store(element(array_span(t@data), usize(1)), u8(1)); let ok = gg(t); } else { unit };'),w('if (usize(1) < len(array_span(t@data))) { let ok = gg(t); store(element(array_span(t@data), usize(1)), u8(1)); } else { unit };')),
'length through a call':(GR%'unit',w('let r = sz(t);'+IX.replace('g','G')) if 0 else w('let ok = gg(t); let k = sz(t); let ok2 = gg(t); let k2 = sz(t);'),w('let k = sz(t); let ok = gg(t); if (usize(1) < k) { store(element(array_span(t@data), usize(1)), u8(1)); } else { unit };')),
}
x='nl_x'
for n,(D,g,b) in A.items():
  R=[(run('/tmp/p18/nl_57',f(D,*q)),run('/tmp/p18/nl_x',f(D,*q))) for q in [(g,),(g,g),(b,),(g,b),(b,g),(g,b,g)]]
  print('DIFF' if any(a!=c for a,c in R) else 'same',n,[(a[0],c[0]) for a,c in R],R[0][0][1][11:120],'|',R[2][0][1][11:120])
