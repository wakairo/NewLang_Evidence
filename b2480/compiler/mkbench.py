"""b.nl = the S3 library + list_count (change 2) + move_last, all of them reached from main."""
s=open('pank/s3.nl').read()
CNT='''fn list_count(head: ptr<Node>, tail: ptr<Node>, key: u32, s: ref<read, LifetimeDomain>) -> u32 {
  let r = ref_from_ptr(read, head, s); let first = read(r@next);
  loop (c = first, n = u32(0)) { match c { None => { break n; }, Some(p) => { if (b2480_same(p, tail)) { break n; } else {
    let q = ref_from_ptr(read, p, s); let k = read(q@key); let nx = read(q@next);
    if (k == key) { if (n < u32(1000000000)) { continue(nx, n + u32(1)); } else { break n; } } else { continue(nx, n); } } } } }
}
'''
MV='''fn move_last(tail: ptr<Node>, x: ptr<Node>, s: ref<read, LifetimeDomain>) -> unit {
  let rx = ref_from_ptr(read, x, s); let n = read(rx@next); let p = read(rx@prev);
  match p { None => { unit }, Some(q) => { let w = ref_from_ptr(write, q, s); store(w@next, n); } };
  match n { None => { unit }, Some(q) => { let w = ref_from_ptr(write, q, s); store(w@prev, p); } };
  let rt = ref_from_ptr(write, tail, s); let l = read(rt@prev);
  let wx = ref_from_ptr(write, x, s);
  store(wx@prev, l); store(wx@next, Option<ptr<Node>>::Some(tail)); store(rt@prev, Option<ptr<Node>>::Some(x));
  match l { None => { unit }, Some(q) => { let w = ref_from_ptr(write, q, s); store(w@next, Option<ptr<Node>>::Some(x)); } };
}
'''
a='    if (op == u32(99)) {'
assert s.count(a)==1
N='''    if (op == u32(110)) { let k = b2480_in(); let n = list_count(head, tail, k, s); b2480_out(u32(1110)); b2480_out(n); b2480_out(u32(1010)); } else {
'''
M='''    if (op == u32(109)) { let k = b2480_in(); let f = list_find(head, tail, k, s); match f { None => { unit }, Some(p) => { move_last(tail, p, s); } }; } else {
'''
z=' else { unit } } } } };'
assert s.count(z)==1
def mk(add,lib,k): return s.replace('fn serve(',lib+'fn serve(').replace(a,add+a).replace(z,z[:-1]+' }'*k+';')
open('pank/c2.nl','w').write(mk(N,CNT,1)); open('pank/bm.nl','w').write(mk(N+M,CNT+MV,2))
