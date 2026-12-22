fn f(a: ref<write,Array<u8,4>>) -> unit { loop (i = usize(0)) { if (i < usize(4)) { store(element(array_span(a), i), u8(9)); continue(i + usize(1)); } else { break unit; } } }
fn main() -> unit { let x = Array<u8,4>{u8(0),u8(0),u8(0),u8(0)}; loan_write(x) { |p| f(p) }; let g = loan_read(x) { |r| read(element(array_span(r), usize(0))) }; let y = g + u8(250); unit }
