sum Pos { At(usize), Missing, }
fn at(s: span<read,u32>, i: usize) -> usize {
 if (i < len(s)) {
 let e = read(element(s, i));
 usize(e) }
 else { usize(80) } }
fn work(s: span<read,u32>, n: usize, k: usize) -> Pos {
 let r = loop (i = usize(0)) {
 if (i < n) {
 if (len(s) <= i) {
 return Pos::At(i); }
 else { unit };
 let q = read(element(s, i));
 continue(i + usize(1)); }
 else { break unit; } };
 Pos::Missing }
fn count(s: span<read,u32>, n: usize, k: usize) -> usize { match work(s, n, k) { At(j) => { if (j < usize(50)) { j + usize(100) } else { usize(1) } }, Missing => { usize(2) }, } }
fn f(n: usize, k: usize, z: usize) -> usize {
 match try_heap_array<u32>(usize(3)) { None => { usize(91) }, Some(h) => {
 let e = loan_read(h) { |r| count(array_span(r), n, k) };
 release_heap(h);
 e }, } }
fn main() -> unit {
 let v0 = f(usize(0), usize(0), usize(3));
 assert(v0 == usize(2) || v0 == usize(91));
 let v1 = f(usize(1), usize(0), usize(3));
 assert(v1 == usize(2) || v1 == usize(91));
 let v2 = f(usize(1), usize(5), usize(0));
 assert(v2 == usize(2) || v2 == usize(91));
 let v3 = f(usize(3), usize(0), usize(1));
 assert(v3 == usize(2) || v3 == usize(91));
 let v4 = f(usize(3), usize(2), usize(0));
 assert(v4 == usize(2) || v4 == usize(91));
 let v5 = f(usize(4), usize(9), usize(2));
 assert(v5 == usize(91) || v5 == usize(103));
 let v6 = f(usize(6), usize(5), usize(5));
 assert(v6 == usize(91) || v6 == usize(103));
 unit
}
