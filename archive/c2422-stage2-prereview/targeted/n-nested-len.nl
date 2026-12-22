fn f(a: ref<write,Array<u8,4>>) -> unit { let z = Array<u8,8>{u8(1),u8(2),u8(3),u8(4),u8(5),u8(6),u8(7),u8(8)}; loan_write(z) { |q| let n = len(array_span(q)); loop (i = usize(0)) { if (i < n) { store(element(array_span(a), i), u8(9)); continue(i + usize(1)); } else { break unit; } } } }
fn main() -> unit { let x = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_write(x) { |p| f(p) }; unit }
