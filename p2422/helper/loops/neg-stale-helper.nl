fn h(a: ref<write,Array<u8,4>>) -> unit { loop (i = usize(0)) { if (i < usize(4)) { let o = replace(element(array_span(a), i), u8(250)); continue(i + usize(1)); } else { break unit; } } }
fn main() -> unit { let xs = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_write(xs) { |a| h(a) }; let z = loan_read(xs) { |a| read(element(array_span(a), usize(2))) }; let q = z + u8(10); unit }
