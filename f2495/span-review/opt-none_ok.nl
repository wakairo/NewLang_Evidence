fn see(x: u8) -> unit { unit }
fn g(o: Option<span<read,u8>>, i: usize) -> unit { match o { None => { see(u8(0)) }, Some(s) => { if (i < len(s)) { see(read(element(s, i))) } else { unit } }, } }
fn main() -> unit {
let a = Array<u8,3>{u8(1),u8(2),u8(3)}; let b = Array<u8,9>{u8(1),u8(2),u8(3),u8(1),u8(2),u8(3),u8(1),u8(2),u8(3)};loan_read(a) { |p| loan_read(b) { |z| g(Option<span<read,u8>>::None, usize(5)) } };
 unit }
