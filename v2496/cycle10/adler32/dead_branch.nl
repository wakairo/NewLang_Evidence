fn f(s: span<read,u8>) -> u8 { if (len(s) >= usize(16)) { read(element(s, usize(15))) } else { u8(1) } }
fn main() -> unit { let t = Array<u8,3>{u8(1),u8(2),u8(3)}; let x = loan_read(t) { |r| f(array_span(r)) }; assert(x == u8(1)); unit }
