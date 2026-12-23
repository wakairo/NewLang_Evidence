fn set(a: ref<write,Array<u8,5>>, i: usize) -> unit { loop (k = usize(0)) { if (i < usize(5)) { store(element(array_span(a), i), u8(9)); break unit; } else { break unit; } } }
fn main() -> unit { let a = Array<u8,5>{u8(5),u8(3),u8(4),u8(1),u8(2)}; loan_write(a) { |r| set(r, usize(2)) }; let z = loan_read(a) { |r| read(element(array_span(r), usize(2))) }; assert(z == u8(9)); unit }
