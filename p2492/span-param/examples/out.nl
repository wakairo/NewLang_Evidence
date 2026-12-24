fn f(a: span<read,u8>) -> u8 { read(element(a, usize(1))) }
fn main() -> unit { let a = Array<u8,3>{u8(1),u8(2),u8(3)}; let b = Array<u8,5>{u8(9),u8(8),u8(7),u8(6),u8(5)}; let x = loan_read(a) { |z| f(array_span(z)) }; unit }
