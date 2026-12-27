import subprocess,os,sys
F=sys.argv[1] if len(sys.argv)>1 else '/tmp/b/rec/newlangc'
G={};B={}
G['fact']='''fn fact(n: u64) -> u64 { if (n < u64(2)) { return u64(1); } else { unit }; let r = fact(n - u64(1)); if (r < u64(1000000)) { if (n < u64(1000)) { r * n } else { r } } else { r } }
fn main() -> unit { let r = fact(u64(6)); assert(r == u64(720)); unit }'''
G['fib']='''fn fib(n: m32) -> m32 { if (n == m32(0)) { return m32(0); } else { unit }; if (n == m32(1)) { return m32(1); } else { unit }; let a = fib(n - m32(1)); let b = fib(n - m32(2)); a + b }
fn main() -> unit { let r = fib(m32(20)); assert(r == m32(6765)); unit }'''
G['count_out']='''fn walk(n: usize, out: ref<write,usize>) -> unit {
 if (n == usize(0)) { return unit; } else { unit };
 let c = read(out); if (c < usize(1000)) { store(out, c + usize(1)); } else { unit };
 walk(n - usize(1), out) }
fn main() -> unit { let c = usize(0); loan_write(c) { |p| walk(usize(9), p) }; assert(c == usize(9)); unit }'''
G['span_sum']='''fn sum(a: span<read,u8>, i: usize) -> u32 {
 if (i < len(a)) { let r = sum(a, i + usize(1)); if (r < u32(100000)) { r + u32(read(element(a, i))) } else { r } } else { u32(0) } }
fn main() -> unit { let d = Array<u8,4>{u8(1),u8(2),u8(3),u8(250)}; let r = loan_read(d) { |p| sum(array_span(p), usize(0)) }; assert(r == u32(256)); unit }'''
G['span_fill']='''fn fill(a: span<write,u8>, v: u8) -> unit {
 let n = len(a); if (n == usize(0)) { return unit; } else { unit };
 store(element(a, usize(0)), v); fill(subspan(a, usize(1), n - usize(1)), v) }
fn main() -> unit { let d = Array<u8,4>{u8(1),u8(2),u8(3),u8(250)}; loan_write(d) { |p| fill(array_span(p), u8(7)) }; let x = loan_read(d) { |p| read(element(array_span(p), usize(3))) }; assert(x == u8(7)); unit }'''
G['quicksort']='''fn swap2(a: span<write,u8>, i: usize, j: usize) -> unit { if (i < len(a)) { if (j < len(a)) { let x = read(element(a,i)); store(element(a,i), read(element(a,j))); store(element(a,j), x); } else { unit } } else { unit } }
fn part(a: span<write,u8>) -> usize { let n = len(a); if (n == usize(0)) { return usize(0); } else { unit }; let p = read(element(a, usize(0)));
 loop (i = usize(1), k = usize(0)) { if (i < n) { if (read(element(a,i)) < p) { if (k + usize(1) < n) { swap2(a, i, k + usize(1)); continue(i + usize(1), k + usize(1)); } else { continue(i + usize(1), k); } } else { continue(i + usize(1), k); } } else { swap2(a, usize(0), k); return k; } } }
fn sort(a: span<write,u8>) -> unit { let n = len(a); if (n < usize(2)) { return unit; } else { unit };
 let k = part(a); if (k < n) { sort(subspan(a, usize(0), k)); sort(subspan(a, k + usize(1), n - k - usize(1))); } else { unit }; unit }
fn main() -> unit { let d = Array<u8,6>{u8(5),u8(2),u8(9),u8(1),u8(5),u8(0)}; loan_write(d) { |p| sort(array_span(p)) };
 let x = loan_read(d) { |p| read(element(array_span(p), usize(0))) }; assert(x == u8(0)); let y = loan_read(d) { |p| read(element(array_span(p), usize(5))) }; assert(y == u8(9)); let z = loan_read(d) { |p| read(element(array_span(p), usize(2))) }; assert(z == u8(2)); unit }'''
G['tree']='''struct Node { left: usize, right: usize, value: u32 }
fn total(t: span<read,Node>, i: usize, fuel: usize) -> u32 {
 if (fuel == usize(0)) { return u32(0); } else { unit };
 if (i < len(t)) { let n = element(t, i); let l = total(t, read(n@left), fuel - usize(1)); let r = total(t, read(n@right), fuel - usize(1));
  if (l < u32(1000)) { if (r < u32(1000)) { if (read(n@value) < u32(1000)) { l + r + read(n@value) } else { l } } else { l } } else { l } } else { u32(0) } }
fn main() -> unit { let t = Array<Node,3>{Node{left:usize(1),right:usize(2),value:u32(5)},Node{left:usize(9),right:usize(9),value:u32(6)},Node{left:usize(9),right:usize(9),value:u32(7)}};
 let r = loan_read(t) { |p| total(array_span(p), usize(0), usize(8)) }; assert(r == u32(18)); unit }'''
G['tree_out']='''struct Node { left: usize, right: usize, value: usize }
fn count(t: span<read,Node>, i: usize, out: ref<write,usize>) -> unit {
 if (i < len(t)) { let n = element(t, i); let c = read(out); if (c < usize(100)) { store(out, c + usize(1)); } else { return unit; };
  let l = read(n@left); count(t, l, out); let r = read(n@right); count(t, r, out) } else { unit } }
fn main() -> unit { let t = Array<Node,3>{Node{left:usize(1),right:usize(2),value:usize(5)},Node{left:usize(9),right:usize(9),value:usize(6)},Node{left:usize(9),right:usize(9),value:usize(7)}}; let c = usize(0);
 loan_read(t) { |p| loan_write(c) { |q| count(array_span(p), usize(0), q) } }; assert(c == usize(3)); unit }'''
G['parser']='''struct P { at: usize, bad: bool }
fn expr(s: span<read,u8>, p: ref<write,P>, depth: usize) -> u32 { let a = term(s, p, depth); let i = read(p@at);
 if (i < len(s)) { if (read(element(s,i)) == u8(43)) { store(p@at, i + usize(1)); let b = expr(s, p, depth); if (a < u32(10000)) { if (b < u32(10000)) { a + b } else { u32(0) } } else { u32(0) } } else { a } } else { a } }
fn term(s: span<read,u8>, p: ref<write,P>, depth: usize) -> u32 { let i = read(p@at);
 if (i < len(s)) { let c = read(element(s,i)); store(p@at, i + usize(1));
  if (c == u8(40)) { if (depth == usize(0)) { store(p@bad, true); return u32(0); } else { unit }; let v = expr(s, p, depth - usize(1)); let j = read(p@at); if (j < len(s)) { store(p@at, j + usize(1)); } else { store(p@bad, true); }; v }
  else { if (c >= u8(48)) { u32(c - u8(48)) } else { store(p@bad, true); u32(0) } } } else { store(p@bad, true); u32(0) } }
fn main() -> unit { let d = Array<u8,7>{u8(40),u8(49),u8(43),u8(50),u8(41),u8(43),u8(51)}; let p = P{at:usize(0),bad:false};
 let r = loan_read(d) { |s| loan_write(p) { |q| expr(array_span(s), q, usize(10)) } }; assert(r == u32(6)); assert(!p@bad); unit }'''
G['struct_val']='''struct Q { x: u8, y: u8 }
struct R { a: u32, b: bool, c: Q }
fn f(n: u32, r: R) -> R { if (n == u32(0)) { return r; } else { unit }; f(n - u32(1), R{a: n, b: !r@b, c: Q{x:u8(1),y:u8(2)}}) }
fn main() -> unit { let r = f(u32(3), R{a:u32(9),b:false,c:Q{x:u8(0),y:u8(0)}}); assert(r@a == u32(1)); assert(r@b); unit }'''
G['option']='''fn find(a: span<read,u8>, i: usize, x: u8) -> Option<usize> { if (i < len(a)) { if (read(element(a,i)) == x) { return Option<usize>::Some(i); } else { unit }; find(a, i + usize(1), x) } else { Option<usize>::None } }
fn main() -> unit { let d = Array<u8,3>{u8(4),u8(5),u8(6)}; let r = loan_read(d) { |p| find(array_span(p), usize(0), u8(6)) }; match r { None => { assert(false) }, Some(i) => { assert(i == usize(2)) }, }; unit }'''
G['option_arg']='''fn f(n: usize, o: Option<u32>) -> u32 { if (n == usize(0)) { match o { None => { u32(0) }, Some(v) => { v }, } } else { f(n - usize(1), Option<u32>::Some(u32(8))) } }
fn main() -> unit { let r = f(usize(2), Option<u32>::None); assert(r == u32(8)); unit }'''
G['sum_ref']='''sum E { A(u32), B }
fn f(n: usize, e: ref<write,E>) -> unit { if (n == usize(0)) { return unit; } else { unit }; store(e, E::A(u32(n % usize(9)))); f(n - usize(1), e) }
fn main() -> unit { let e = E::B; loan_write(e) { |p| f(usize(3), p) }; match e { A(x) => { assert(x == u32(1)) }, B => { assert(false) }, }; unit }'''
G['two_refs']='''fn f(n: usize, a: ref<write,u32>, b: ref<write,u32>) -> unit { if (n == usize(0)) { return unit; } else { unit }; store(a, u32(1)); store(b, u32(2)); f(n - usize(1), b, a) }
fn main() -> unit { let x = u32(0); let y = u32(0); loan_write(x) { |p| loan_write(y) { |q| f(usize(1), p, q) } }; assert(x == u32(1)); loan_write(x) { |p| f(usize(1), p, p) }; assert(x == u32(2)); unit }'''
G['array_ref']='''fn f(n: usize, a: ref<write,Array<u32,4>>, k: ref<read,u32>) -> u32 { if (n < usize(4)) { store(element(array_span(a), n), u32(n)); f(n + usize(1), a, k) } else { read(k) } }
fn main() -> unit { let d = Array<u32,4>{u32(9),u32(9),u32(9),u32(9)}; let r = loan_write(d) { |p| f(usize(0), p, element(array_span(p), usize(2))) }; assert(r == u32(2)); unit }'''
G['heap']='''fn go(a: span<write,u32>, n: usize) -> unit { if (n == usize(0)) { return unit; } else { unit }; let m = n - usize(1); if (m < len(a)) { store(element(a,m), u32(m % usize(100))); } else { unit }; go(a, m) }
fn main() -> unit { match try_heap_array<u32>(usize(10)) { None => { unit }, Some(h) => { loan_write(h) { |p| go(array_span(p), usize(10)) }; let x = loan_read(h) { |p| read(element(array_span(p), usize(7))) }; assert(x == u32(7)); release_heap(h); unit }, }; unit }'''
G['local_owner']='''fn go(n: usize) -> usize { if (n == usize(0)) { return usize(0); } else { unit }; let r = match try_heap_array<u8>(n) { None => { usize(0) }, Some(h) => { let k = go(n - usize(1)); release_heap(h); k }, }; if (r < usize(100)) { r + usize(1) } else { r } }
fn main() -> unit { let r = go(usize(5)); assert(r == usize(5)); unit }'''
G['helper_between']='''fn a(n: usize, x: ref<write,u32>) -> unit { if (n == usize(0)) { return unit; } else { unit }; bump(x); b(n, x) }
fn bump(x: ref<write,u32>) -> unit { let v = read(x); if (v < u32(10)) { store(x, v + u32(1)); } else { unit }; unit }
fn b(n: usize, x: ref<write,u32>) -> unit { if (n > usize(0)) { a(n - usize(1), x) } else { unit } }
fn main() -> unit { let v = u32(0); loan_write(v) { |p| a(usize(3), p) }; assert(v == u32(3)); unit }'''
G['two_cycles']='''fn f(n: usize) -> usize { if (n == usize(0)) { usize(0) } else { g(n); f(n - usize(1)) } }
fn g(n: usize) -> usize { if (n == usize(0)) { usize(0) } else { g(n - usize(1)) } }
fn main() -> unit { let r = f(usize(3)); assert(r == usize(0)); unit }'''
G['main_cycle']='''fn main() -> unit { let r = go(usize(3)); assert(r == usize(0)); unit }
fn go(n: usize) -> usize { if (n == usize(77)) { main(); usize(1) } else { usize(0) } }'''
G['hanoi']='''fn hanoi(n: u32, from: u8, to: u8, via: u8, moves: ref<write,u32>) -> unit { if (n == u32(0)) { return unit; } else { unit }; hanoi(n - u32(1), from, via, to, moves); let m = read(moves); if (m < u32(100000)) { store(moves, m + u32(1)); } else { unit }; hanoi(n - u32(1), via, to, from, moves) }
fn main() -> unit { let m = u32(0); loan_write(m) { |p| hanoi(u32(5), u8(0), u8(1), u8(2), p) }; assert(m == u32(31)); unit }'''
G['loop_inside']='''fn dfs(e: span<read,u8>, seen: span<write,bool>, n: usize, at: usize) -> unit { if (at < len(seen)) { if (read(element(seen, at))) { return unit; } else { unit }; store(element(seen, at), true); loop (j = usize(0)) { if (j < n) { if (at < usize(100)) { if (n < usize(100)) { let k = at * n + j; if (k < len(e)) { if (read(element(e, k)) == u8(1)) { dfs(e, seen, n, j) } else { unit } } else { unit } } else { unit } } else { unit }; continue(j + usize(1)); } else { return unit; } } } else { unit } }
fn main() -> unit { let e = Array<u8,9>{u8(0),u8(1),u8(0),u8(0),u8(0),u8(0),u8(1),u8(0),u8(0)}; let s = Array<bool,3>{false,false,false}; loan_read(e) { |p| loan_write(s) { |q| dfs(array_span(p), array_span(q), usize(3), usize(0)) } }; let x = loan_read(s) { |q| read(element(array_span(q), usize(1))) }; assert(x); let y = loan_read(s) { |q| read(element(array_span(q), usize(2))) }; assert(!y); unit }'''
# wrong programs
B['result_known']='''fn f(n: usize) -> usize { if (n == usize(0)) { usize(0) } else { f(n - usize(1)) } }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let r = f(usize(3)); let x = loan_read(d) { |p| read(element(array_span(p), r)) }; unit }'''
B['result_inside']='''fn f(a: span<read,u8>, n: usize) -> usize { if (n == usize(0)) { return usize(99); } else { unit }; let r = f(a, n - usize(1)); let x = read(element(a, r)); r }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let r = loan_read(d) { |p| f(array_span(p), usize(1)) }; unit }'''
B['ref_kept']='''fn f(a: span<read,u8>, i: ref<write,usize>, n: usize) -> u8 { if (n == usize(0)) { store(i, usize(99)); return u8(0); } else { unit };
 if (read(i) < len(a)) { f(a, i, n - usize(1)); read(element(a, read(i))) } else { u8(0) } }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let i = usize(0); let r = loan_read(d) { |p| loan_write(i) { |q| f(array_span(p), q, usize(1)) } }; unit }'''
B['ref_kept_outer']='''fn f(i: ref<write,usize>, n: usize) -> unit { store(i, usize(99)); if (n > usize(0)) { f(i, n - usize(1)) } else { unit } }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let i = usize(0); loan_write(i) { |q| f(q, usize(1)) }; let r = loan_read(d) { |p| read(element(array_span(p), i)) }; unit }'''
B['mutual_kept']='''fn f(a: span<read,u8>, i: ref<write,usize>, n: usize) -> u8 { if (read(i) < len(a)) { g(a, i, n); read(element(a, read(i))) } else { u8(0) } }
fn g(a: span<read,u8>, i: ref<write,usize>, n: usize) -> unit { store(i, usize(99)); if (n > usize(0)) { f(a, i, n - usize(1)); unit } else { unit } }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let i = usize(0); let r = loan_read(d) { |p| loan_write(i) { |q| f(array_span(p), q, usize(1)) } }; unit }'''
B['alias_ref']='''fn f(a: span<read,u8>, i: ref<write,usize>, j: ref<write,usize>, n: usize) -> u8 { if (len(a) == usize(0)) { return u8(0); } else { unit }; store(i, usize(0)); store(j, usize(99)); if (n > usize(0)) { f(a, i, j, n - usize(1)) } else { read(element(a, read(i))) } }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let i = usize(0); let r = loan_read(d) { |p| loan_write(i) { |q| f(array_span(p), q, q, usize(1)) } }; unit }'''
B['alias_rw']=B['alias_ref'].replace('i: ref<write,usize>','i: ref<read,usize>').replace('store(i, usize(0));','if (read(i) < len(a)) { unit } else { return u8(0); };')
B['alias_field']='''struct S { x: usize, y: usize }
fn f(a: span<read,u8>, s: ref<write,S>, j: ref<write,usize>, n: usize) -> u8 { if (len(a) == usize(0)) { return u8(0); } else { unit }; store(s@y, usize(0)); store(j, usize(99)); if (n > usize(0)) { f(a, s, j, n - usize(1)) } else { read(element(a, read(s@y))) } }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let s = S{x:usize(0),y:usize(0)}; let r = loan_read(d) { |p| loan_write(s) { |q| f(array_span(p), q, q@y, usize(1)) } }; unit }'''
B['alias_field_rev']='''struct S { x: usize, y: usize }
fn f(a: span<read,u8>, j: ref<write,usize>, s: ref<write,S>, n: usize) -> u8 { if (len(a) == usize(0)) { return u8(0); } else { unit }; store(j, usize(0)); store(s, S{x:usize(0),y:usize(99)}); if (n > usize(0)) { f(a, j, s, n - usize(1)) } else { read(element(a, read(j))) } }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let s = S{x:usize(0),y:usize(0)}; let r = loan_read(d) { |p| loan_write(s) { |q| f(array_span(p), q@y, q, usize(1)) } }; unit }'''
B['alias_elem_span']='''fn f(a: span<read,u8>, t: span<write,usize>, j: ref<write,usize>, n: usize) -> u8 { if (len(a) == usize(0)) { return u8(0); } else { unit }; if (len(t) == usize(0)) { return u8(0); } else { unit }; store(j, usize(0)); store(element(t, usize(0)), usize(99)); if (n > usize(0)) { f(a, t, j, n - usize(1)) } else { read(element(a, read(j))) } }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let s = Array<usize,2>{usize(0),usize(0)}; let r = loan_read(d) { |p| loan_write(s) { |q| f(array_span(p), array_span(q), element(array_span(q), usize(0)), usize(1)) } }; unit }'''
B['alias_span_elem']=B['alias_elem_span'].replace('store(j, usize(0)); store(element(t, usize(0)), usize(99));','store(element(t, usize(0)), usize(0)); store(j, usize(99));').replace('read(element(a, read(j)))','read(element(a, read(element(t, usize(0)))))')
B['alias_array']='''fn f(a: span<read,u8>, t: ref<write,Array<usize,2>>, j: ref<write,usize>, n: usize) -> u8 { if (len(a) == usize(0)) { return u8(0); } else { unit }; store(element(array_span(t), usize(1)), usize(0)); store(j, usize(99)); if (n > usize(0)) { f(a, t, j, n - usize(1)) } else { read(element(a, read(element(array_span(t), usize(1))))) } }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let s = Array<usize,2>{usize(0),usize(0)}; let r = loan_read(d) { |p| loan_write(s) { |q| f(array_span(p), q, element(array_span(q), usize(1)), usize(1)) } }; unit }'''
B['alias_array_span']='''fn f(a: span<read,u8>, t: ref<write,Array<usize,2>>, s: span<write,usize>, n: usize) -> u8 { if (len(a) == usize(0)) { return u8(0); } else { unit }; if (len(s) == usize(0)) { return u8(0); } else { unit }; store(element(array_span(t), usize(1)), usize(0)); store(element(s, usize(0)), usize(99)); if (n > usize(0)) { f(a, t, s, n - usize(1)) } else { read(element(a, read(element(array_span(t), usize(1))))) } }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let s = Array<usize,2>{usize(0),usize(0)}; let r = loan_read(d) { |p| loan_write(s) { |q| f(array_span(p), q, subspan(array_span(q), usize(1), usize(1)), usize(1)) } }; unit }'''
B['alias_spans']='''fn f(a: span<read,u8>, t: span<write,usize>, s: span<write,usize>, n: usize) -> u8 { if (len(a) == usize(0)) { return u8(0); } else { unit }; if (len(s) == usize(0)) { return u8(0); } else { unit }; if (len(t) == usize(0)) { return u8(0); } else { unit }; store(element(t, usize(0)), usize(0)); store(element(s, usize(0)), usize(99)); if (n > usize(0)) { f(a, t, s, n - usize(1)) } else { read(element(a, read(element(t, usize(0))))) } }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let s = Array<usize,2>{usize(0),usize(0)}; let r = loan_read(d) { |p| loan_write(s) { |q| f(array_span(p), array_span(q), array_span(q), usize(1)) } }; unit }'''
B['alias_two_read']='''struct S { x: usize, y: usize }
fn f(a: span<read,u8>, r: ref<read,S>, t: ref<read,S>, w: ref<write,usize>, n: usize) -> u8 { if (read(r@y) < len(a)) { if (read(t@y) < len(a)) { store(w, usize(99)); if (n > usize(0)) { f(a, r, t, w, n - usize(1)) } else { if (read(r@y) == usize(99)) { read(element(a, read(t@y))) } else { u8(0) } } } else { u8(0) } } else { u8(0) } }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let s = S{x:usize(0),y:usize(0)}; let r = loan_read(d) { |p| loan_write(s) { |q| f(array_span(p), q, q, q@y, usize(1)) } }; unit }'''
B['alias_sum']='''struct S { o: Option<usize>, y: usize }
fn f(a: span<read,u8>, s: ref<write,Option<usize>>, j: ref<write,Option<usize>>, n: usize) -> u8 { if (len(a) == usize(0)) { return u8(0); } else { unit }; store(s, Option<usize>::Some(usize(0))); store(j, Option<usize>::Some(usize(99))); if (n > usize(0)) { f(a, s, j, n - usize(1)) } else { match read(s) { None => { u8(0) }, Some(i) => { read(element(a, i)) }, } } }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let s = Option<usize>::None; let r = loan_read(d) { |p| loan_write(s) { |q| f(array_span(p), q, q, usize(1)) } }; unit }'''
B['ptr_param']='''fn f(p: ptr<u8>, n: usize) -> unit { if (n > usize(0)) { f(p, n - usize(1)) } else { unit } }
fn main() -> unit { unit }'''
B['heap_param']='''fn f(h: HeapArray<u8>, n: usize) -> unit { if (n > usize(0)) { f(h, n - usize(1)) } else { release_heap(h) } }
fn main() -> unit { unit }'''
B['heap_ref']='''fn f(h: ref<write,HeapArray<u8>>, n: usize) -> unit { if (n > usize(0)) { f(h, n - usize(1)) } else { unit } }
fn main() -> unit { unit }'''
B['arity']='''fn f(n: usize) -> unit { if (n > usize(0)) { f() } else { unit } }
fn main() -> unit { unit }'''
B['underflow']='''fn f(n: usize) -> unit { f(n - usize(1)) }
fn main() -> unit { unit }'''
B['span_effect']='''fn f(a: span<write,usize>, d: span<read,u8>, n: usize) -> u8 { if (len(a) == usize(0)) { return u8(0); } else { unit }; if (n == usize(0)) { store(element(a, usize(0)), usize(99)); return u8(0); } else { unit }; if (read(element(a, usize(0))) < len(d)) { f(a, d, n - usize(1)); read(element(d, read(element(a, usize(0))))) } else { u8(0) } }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let s = Array<usize,2>{usize(0),usize(0)}; let r = loan_read(d) { |p| loan_write(s) { |q| f(array_span(q), array_span(p), usize(1)) } }; unit }'''
B['struct_effect']='''struct S { x: usize, y: usize }
fn f(s: ref<write,S>, d: span<read,u8>, n: usize) -> u8 { if (n == usize(0)) { store(s@y, usize(99)); return u8(0); } else { unit }; if (read(s@y) < len(d)) { f(s, d, n - usize(1)); read(element(d, read(s@y))) } else { u8(0) } }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let s = S{x:usize(0),y:usize(0)}; let r = loan_read(d) { |p| loan_write(s) { |q| f(q, array_span(p), usize(1)) } }; unit }'''
B['struct_effect_outer']='''struct S { x: usize, y: usize }
fn f(s: ref<write,S>, n: usize) -> unit { if (n == usize(0)) { store(s@y, usize(99)); return unit; } else { unit }; f(s, n - usize(1)) }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let s = S{x:usize(0),y:usize(0)}; loan_write(s) { |q| f(q, usize(1)) }; let r = loan_read(d) { |p| read(element(array_span(p), s@y)) }; unit }'''
B['struct_field_outer']='''struct S { x: usize, y: usize }
fn f(s: ref<write,usize>, n: usize) -> unit { if (n == usize(0)) { store(s, usize(99)); return unit; } else { unit }; f(s, n - usize(1)) }
fn main() -> unit { let d = Array<u8,1>{u8(1)}; let s = S{x:usize(0),y:usize(0)}; loan_write(s) { |q| f(q@y, usize(1)) }; let t = s; let r = loan_read(d) { |p| read(element(array_span(p), t@y)) }; unit }'''
if __name__=='__main__':
    only=sys.argv[2:] 
    for kind,S in (('good',G),('bad',B)):
        for k,v in S.items():
            if only and k not in only: continue
            p=f'/tmp/w/r/t/{k}.nl'; open(p,'w').write(v+'\n')
            r=subprocess.run([F,'--check',p],capture_output=True,text=True)
            msg=' | '.join(r.stderr.split('\n')[:1 if not only else 99])[:230 if not only else 3000]
            if kind=='bad': print('BAD ', k, 'REFUSED' if r.returncode==3 else f'*** {r.returncode}', msg); continue
            if r.returncode: print('GOOD',k,'*** check',msg); continue
            c=f'/tmp/w/r/t/{k}.c'
            r=subprocess.run([F,p],capture_output=True,text=True); open(c,'w').write(r.stdout)
            if r.returncode: print('GOOD',k,'*** emit',r.stderr[:300]); continue
            r=subprocess.run(['gcc-14','-std=c17','-O1','-Wall','-Wextra','-Wpedantic','-Werror','-fsanitize=address,undefined',c,'-o',c[:-2]],capture_output=True,text=True)
            if r.returncode: print('GOOD',k,'*** gcc',r.stderr[:400]); continue
            r=subprocess.run([c[:-2]],capture_output=True,text=True)
            print('GOOD',k,'ok' if r.returncode==0 else f'*** run {r.returncode} {r.stderr[:300]}')
