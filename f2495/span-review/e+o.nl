fn see(x: u8) -> unit { unit }
fn g(e: ref<write,usize>, o: Option<span<read,usize>>) -> unit { store(e, usize(1)) }
fn main() -> unit {
let a = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)}; let b = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)}; let u = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};loan_write(a) { |p| loan_read(b) { |z| g(element(array_span(p), usize(1)), Option<span<read,usize>>::Some(array_span(z))) } };
 unit }
