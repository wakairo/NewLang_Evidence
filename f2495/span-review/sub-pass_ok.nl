fn see(x: u8) -> unit { unit }
fn g(s: span<read,u8>, w: span<read,u8>, i: usize) -> unit { if (usize(2) <= len(s)) { let q = subspan(s, usize(1), usize(1)); if (usize(0) < len(q)) { see(read(element(q, usize(0)))) } else { unit } } else { unit } }
fn main() -> unit {
let a = Array<u8,3>{u8(1),u8(2),u8(3)}; let b = Array<u8,9>{u8(1),u8(2),u8(3),u8(1),u8(2),u8(3),u8(1),u8(2),u8(3)};loan_read(a) { |p| loan_read(b) { |z| g(array_span(p), array_span(z), usize(5)) } };
 unit }
