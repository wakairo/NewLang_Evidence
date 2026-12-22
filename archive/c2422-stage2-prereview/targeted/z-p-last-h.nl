fn f(p: ref<write,Array<u8,8>>, q: ref<write,Array<u8,4>>) -> unit { loop (i = usize(0)) { if (i < usize(4)) { store(element(array_span(q), i), u8(9)); continue(i + usize(1)); } else { break unit; } } }
fn main() -> unit { let x = Array<u8,8>{u8(1),u8(2),u8(3),u8(4),u8(5),u8(6),u8(7),u8(8)}; let y = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_write(x) { |p| loan_write(y) { |q| f(p, q) } }; unit }
