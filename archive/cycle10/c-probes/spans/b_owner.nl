fn a(s: span<write,u8>) -> unit { unit }
fn main() -> unit { let x = Array<u8,2>{u8(1),u8(2)}; loan_read(x) { |r| a(array_span(r)) }; unit }
