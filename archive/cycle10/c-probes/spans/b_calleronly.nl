fn at(s: span<read,u8>, i: usize) -> u8 { read(element(s,i)) }
fn main() -> unit { let a = Array<u8,2>{u8(1),u8(2)}; let v = loan_read(a) { |r| at(array_span(r), usize(1)) }; assert(v == u8(2)); unit }
