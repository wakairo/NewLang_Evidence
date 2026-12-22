fn f(a: ref<write,Array<u8,4>>, b: ref<write,Array<u8,4>>) -> unit { let n = len(array_span(b)); loop (i = usize(0)) { if (i < n) { store(element(array_span(a), i), u8(9)); continue(i + usize(1)); } else { break unit; } } }
fn main() -> unit { let x = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_write(x) { |p| f(p, p) }; unit }
