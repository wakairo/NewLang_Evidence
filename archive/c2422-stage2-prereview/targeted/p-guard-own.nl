fn f(a: ref<read,Array<u8,4>>, b: ref<read,Array<u8,8>>, i: usize) -> u8 { if (i < len(array_span(a))) { read(element(array_span(a), i)) } else { u8(0) } }
fn main() -> unit { let x = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let y = Array<u8,8>{u8(1),u8(2),u8(3),u8(4),u8(5),u8(6),u8(7),u8(8)}; let g = loan_read(x) { |p| loan_read(y) { |q| f(p, q, usize(3)) } }; assert(g == u8(4)); unit }
