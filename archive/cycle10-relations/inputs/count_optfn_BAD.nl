fn mk(off: usize, i: usize) -> Option<usize> {
 if (off <= usize(8)) { Option<usize>::Some(usize(8) - off) }
 else { Option<usize>::None } }
fn f(a: ref<read,Array<u8,8>>, off: usize, i: usize, c: bool) -> u8 {
 let s = array_span(a);
 if (off <= usize(8)) { match mk(off, i) { None => { u8(0) }, Some(v) => {
 let q = subspan(s, off, v);
 if (i <= v) { read(element(q, i)) }
 else { u8(0) } }, } }
 else { u8(0) } }
fn coin() -> bool { match try_allocate_one<u8>() { None => { false }, Some(g) => {
 let OneBacking { allocation, raw } = g;
 deallocate(allocation, raw);
 true }, } }
fn main() -> unit {
 let a = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)};
 let o = if (coin()) { usize(0) }
 else {
 if (coin()) { usize(3) }
 else {
 if (coin()) { usize(4) }
 else {
 if (coin()) { usize(8) }
 else { usize(9) } } } };
 let j = if (coin()) { usize(0) }
 else {
 if (coin()) { usize(4) }
 else {
 if (coin()) { usize(5) }
 else { usize(7) } } };
 let k = if (coin()) { true }
 else { false };
 let x = loan_read(a) { |r| f(r, o, j, k) };
 let y = loan_read(a) { |r| f(r, usize(2), usize(3), true) };
 assert(y == u8(6));
 unit }
