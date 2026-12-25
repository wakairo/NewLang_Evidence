# smallest loops: which invariants of a loop parameter are found?
O='/tmp/w/new/min'
A='let a = Array<u8,5>{u8(3), u8(1), u8(4), u8(1), u8(5)}; '
def w(n,f,call='f(array_span(r))',e='u8(3)'): open(f'{O}/{n}.nl','w').write(f+'\nfn main() -> unit { '+A+f'let x = loan_read(a) {{ |r| {call} }}; assert(x == {e}); unit }}\n')
g='let v = read(element(s, IDX)); '
for nm,init,sig,pre in (('len','len(s)','fn f(s: span<read,u8>) -> u8 { ',''),('const','usize(5)','fn f(s: span<read,u8>) -> u8 { ','if (len(s) < usize(5)) { return u8(3); } else { unit }; '),('param','n','fn f(s: span<read,u8>, n: usize) -> u8 { ','if (n > len(s)) { return u8(3); } else { unit }; '),('arr','usize(5)','fn f(r: ref<read,Array<u8,5>>) -> u8 { let s = array_span(r); ','')):
  call={'param':'f(array_span(r), usize(5))','arr':'f(r)'}.get(nm,'f(array_span(r))')
  for k,idx in (('ok','i - usize(1)'),('BAD','i')):
    w(f'down_{nm}_{k}',sig+pre+f'loop (i = {init}) {{ if (i > usize(0)) {{ {g.replace("IDX",idx)}continue(i - usize(1)); }} else {{ return u8(3); }} }} }}',call)
    w(f'downcheck_{nm}_{k}',sig+pre+f'loop (i = {init}) {{ if (i > len(s)) {{ return u8(3); }} else {{ unit }}; if (i > usize(0)) {{ {g.replace("IDX",idx)}continue(i - usize(1)); }} else {{ return u8(3); }} }} }}',call)
  # accumulator index below len that is replaced by the checked counter
  for k,c in (('ok','i'),('BAD','i + usize(1)')):
    w(f'keep_{nm}_{k}',sig+pre+f'if (len(s) == usize(0)) {{ return u8(3); }} else {{ unit }}; loop (i = usize(0), m = usize(0)) {{ if (i < len(s)) {{ let v = read(element(s, m)); continue(i + usize(1), {c}); }} else {{ return u8(3); }} }} }}',call)
  # inner loop inside outer loop
  for k,c in (('ok','<'),('BAD','<=')):
    w(f'nest_{nm}_{k}',sig+pre+f'loop (i = usize(0)) {{ if (i < len(s)) {{ loop (j = usize(0)) {{ if (j {c} len(s)) {{ let v = read(element(s, j)); continue(j + usize(1)); }} else {{ break unit; }} }}; continue(i + usize(1)); }} else {{ return u8(3); }} }} }}',call)
    w(f'nestouter_{nm}_{k}',sig+pre+f'loop (i = usize(0)) {{ if (i {c} len(s)) {{ loop (j = usize(0)) {{ if (j < len(s)) {{ continue(j + usize(1)); }} else {{ break unit; }} }}; let v = read(element(s, i)); continue(i + usize(1)); }} else {{ return u8(3); }} }} }}',call)
# struct cursor field: direct / copied
C='struct Cur { pos: usize, n: usize }\n'
def c(n,body,ret='u8'):
  open(f'{O}/{n}.nl','w').write(C+f'fn f(s: span<read,u8>, c: ref<write,Cur>) -> {ret} {{ {body} }}\nfn main() -> unit {{ {A} let g = Cur {{ pos: usize(2), n: usize(5) }}; let x = loan_read(a) {{ |r| loan_write(g) {{ |z| f(array_span(r), z) }} }}; assert(x == u8(4)); unit }}\n')
for k,o in (('ok','<'),('BAD','<=')):
  c(f'cur_read_{k}',f'let p = read(c@pos); if (p {o} len(s)) {{ read(element(s, p)) }} else {{ u8(0) }}')
  c(f'cur_direct_{k}',f'if (read(c@pos) {o} len(s)) {{ read(element(s, read(c@pos))) }} else {{ u8(0) }}')
  c(f'cur_reread_{k}',f'if (read(c@pos) {o} len(s)) {{ let p = read(c@pos); read(element(s, p)) }} else {{ u8(0) }}')
  c(f'cur_adv_{k}',f'let p = read(c@pos); if (p {o} len(s)) {{ let v = read(element(s, p)); store(c@pos, p + usize(1)); v }} else {{ u8(0) }}')
  c(f'cur_adv_early_{k}',f'let p = read(c@pos); if (p {">=" if k=="ok" else ">"} len(s)) {{ return u8(0); }} else {{ unit }}; let v = read(element(s, p)); store(c@pos, p + usize(1)); v')
