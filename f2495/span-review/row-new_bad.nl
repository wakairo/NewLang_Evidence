fn see(x: u8) -> unit { unit }
fn g(m: span<read,Array<usize,2>>, s: span<write,usize>, t: ref<read,Array<u8,4>>) -> unit { if (usize(0) < len(m)) { if (usize(0) < len(s)) { let e = element(array_span(element(m, usize(0))), usize(0)); let i = read(e); if (i < usize(4)) { store(element(s, usize(0)), usize(99)); see(read(element(array_span(t), read(element(array_span(element(m, usize(0))), usize(0)))))) } else { unit } } else { unit } } else { unit } }
fn main() -> unit {
let a = Array<Array<usize,2>,2>{Array<usize,2>{usize(0),usize(0)},Array<usize,2>{usize(0),usize(0)}}; let b = Array<Array<usize,2>,2>{Array<usize,2>{usize(0),usize(0)},Array<usize,2>{usize(0),usize(0)}};let u = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};loan_read(u) { |t| loan_write(a) { |p| loan_write(b) { |z| g(array_span(p), array_span(element(array_span(p), usize(0))), t) } } };
 unit }
