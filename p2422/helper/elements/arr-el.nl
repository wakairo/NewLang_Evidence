fn p(e: ref<write,u8>) -> unit { store(e, u8(9)); unit }
fn main() -> unit { let xs = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_write(xs) { |a| loop (i = usize(0)) { if (i < usize(4)) { p(element(array_span(a), i)); continue(i + usize(1)); } else { break unit; } } }; let z = loan_read(xs) { |a| read(element(array_span(a), usize(2))) }; assert(z == u8(9)); unit }
