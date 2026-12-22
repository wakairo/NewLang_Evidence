fn h(a: ref<write,Array<u8,4>>) -> unit { let v = array_span(a); loop (i = usize(0)) { if (i < len(v)) { store(element(v, i), u8(9)); continue(i + usize(1)); } else { break unit; } } }
fn main() -> unit { let xs = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_write(xs) { |a| h(a) }; let z = loan_read(xs) { |a| read(element(array_span(a), usize(2))) }; assert(z == u8(9)); unit }
