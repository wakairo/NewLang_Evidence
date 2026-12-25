fn see(x: u8) -> unit { unit }
fn g(s: span<write,usize>) -> unit { if (usize(0) < len(s)) { store(element(s, usize(0)), usize(99)) } else { unit } }
fn main() -> unit {
let a = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)}; let b = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)}; let u = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};loan_read(u) { |t| loan_write(a) { |p| loan_write(b) { |z| store(element(array_span(p), usize(0)), usize(1)); g(subspan(array_span(p), usize(4), usize(0))); let v = read(element(array_span(p), usize(0))); see(read(element(array_span(t), v))) } } };
 unit }
