fn see(x: u8) -> unit { unit }
fn g(r: ref<write,usize>, s: span<write,usize>, t: ref<read,Array<u8,4>>) -> unit { store(r, usize(1)); if (usize(0) < len(s)) { store(element(s, usize(0)), usize(99)) } else { unit }; see(read(element(array_span(t), read(r)))) }
fn h(s: span<write,usize>, w: span<write,usize>, i: usize, t: ref<read,Array<u8,4>>) -> unit { if (i < len(s)) { g(element(s, i), w, t) } else { unit } }
fn main() -> unit {
let a = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)}; let b = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)};let u = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};loan_read(u) { |t| loan_write(a) { |p| loan_write(b) { |z| h(array_span(p), array_span(p), usize(0), t) } } };
 unit }
