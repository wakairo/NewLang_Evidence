fn see(x: u8) -> unit { unit }
fn g(r: ref<write,usize>, q: ref<write,usize>, t: ref<read,Array<u8,4>>) -> unit { store(r, usize(1)); store(q, usize(99)); see(read(element(array_span(t), read(r)))) }
fn main() -> unit {
let a = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)}; let b = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)};let u = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};loan_read(u) { |t| loan_write(a) { |p| loan_write(b) { |z| g(element(array_span(p), usize(0)), element(array_span(z), usize(0)), t) } } };
 unit }
