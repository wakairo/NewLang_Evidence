fn see(x: u8) -> unit { unit }
fn g(r: ref<write,usize>, q: ref<write,usize>, t: ref<read,Array<u8,4>>) -> unit { store(r, usize(1)); store(q, usize(99)); see(read(element(array_span(t), read(r)))) }
fn h(s: span<write,usize>, i: usize, j: usize, t: ref<read,Array<u8,4>>) -> unit { if (i < len(s)) { if (j < len(s)) { g(element(s, i), element(s, j), t) } else { unit } } else { unit } }
fn main() -> unit {
let a = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)}; let b = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)};let u = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};loan_read(u) { |t| loan_write(a) { |p| h(array_span(p), usize(1), usize(1), t) } };
 unit }
