fn see(x: u8) -> unit { unit }
fn g(r: ref<write,Array<usize,4>>, x: span<write,usize>, i: usize, t: ref<read,Array<u8,4>>) -> unit { store(element(array_span(r), usize(2)), usize(1)); if (usize(0) < len(x)) { store(element(x, usize(0)), usize(99)) } else { unit }; let v = read(element(array_span(r), usize(2))); see(read(element(array_span(t), v))) }
fn main() -> unit {
let a = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)}; let b = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)}; let u = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};loan_read(u) { |t| loan_write(a) { |p| loan_write(b) { |z| g(p, subspan(array_span(z), usize(2), usize(2)), usize(2), t) } } };
 unit }
