fn see(x: u8) -> unit { unit }
struct S { a: usize, z: usize }
fn g(s: span<write,S>, q: span<write,S>, t: ref<read,Array<u8,4>>) -> unit { if (usize(0) < len(s)) { if (usize(0) < len(q)) { store(element(s, usize(0)), S { a: usize(1), z: usize(0) }); store(element(q, usize(0)), S { a: usize(99), z: usize(0) }); let v = read(element(s, usize(0))); see(read(element(array_span(t), v@a))) } else { unit } } else { unit } }
fn main() -> unit {
let a = Array<S,2>{S { a: usize(0), z: usize(0) },S { a: usize(0), z: usize(0) }}; let b = Array<S,2>{S { a: usize(0), z: usize(0) },S { a: usize(0), z: usize(0) }};let u = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};loan_read(u) { |t| loan_write(a) { |p| loan_write(b) { |z| g(array_span(p), array_span(p), t) } } };
 unit }
