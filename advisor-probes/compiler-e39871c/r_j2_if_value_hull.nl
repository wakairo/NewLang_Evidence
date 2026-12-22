fn f(a: ref<read,Array<u8,4>>, c: bool) -> u8 { let i = if (c) { usize(3) } else { usize(1) }; read(element(array_span(a), i)) }
fn main() -> unit { let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let z = loan_read(a) { |r| f(r, true) }; assert(z == u8(4)); unit }
