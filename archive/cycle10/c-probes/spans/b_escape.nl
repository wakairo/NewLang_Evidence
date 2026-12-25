fn a(s: span<read,u8>) -> usize { len(s) }
fn main() -> unit { let a1 = Array<u8,2>{u8(1),u8(2)}; let q = loan_read(a1) { |r| array_span(r) }; let n = a(q); unit }
