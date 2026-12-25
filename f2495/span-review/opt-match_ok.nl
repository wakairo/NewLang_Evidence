fn see(x: u8) -> unit { unit }
fn g(r: ref<write,Array<usize,4>>, o: Option<span<write,usize>>, t: ref<read,Array<u8,4>>) -> unit { store(element(array_span(r), usize(0)), usize(1)); match o { None => { unit }, Some(s) => { if (usize(0) < len(s)) { store(element(s, usize(0)), usize(99)) } else { unit } }, }; see(read(element(array_span(t), read(element(array_span(r), usize(0)))))) }
fn h(r: ref<write,Array<usize,4>>, w: span<write,usize>, c: bool, m: Option<usize>, t: ref<read,Array<u8,4>>) -> unit { g(r, match m { None => { Option<span<write,usize>>::None }, Some(k) => { Option<span<write,usize>>::Some(w) }, }, t) }
fn main() -> unit {
let a = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)}; let b = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)};let u = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};loan_read(u) { |t| loan_write(a) { |p| loan_write(b) { |z| h(p, array_span(z), true, Option<usize>::Some(usize(1)), t) } } };
 unit }
