fn see(x: u8) -> unit { unit }
fn g(o: Option<span<read,u8>>, v: Option<span<read,u8>>, i: usize) -> unit { match o { None => { unit }, Some(s) => { match v { None => { unit }, Some(w) => { if (i < len(w)) { see(read(element(s, i))) } else { unit } }, } }, } }
fn main() -> unit {
let a = Array<u8,3>{u8(1),u8(2),u8(3)}; let b = Array<u8,9>{u8(1),u8(2),u8(3),u8(1),u8(2),u8(3),u8(1),u8(2),u8(3)};loan_read(a) { |p| loan_read(b) { |z| g(Option<span<read,u8>>::Some(array_span(p)), Option<span<read,u8>>::Some(array_span(z)), usize(5)) } };
 unit }
