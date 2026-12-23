fn get(a: ref<read,Array<u8,5>>, i: usize) -> u8 { if (i < usize(5)) { read(element(array_span(a), i)) } else { u8(0) } }
fn main() -> unit { let a = Array<u8,5>{u8(5),u8(3),u8(4),u8(1),u8(2)}; let z = loan_read(a) { |r| get(r, usize(2)) }; assert(z == u8(4)); unit }
