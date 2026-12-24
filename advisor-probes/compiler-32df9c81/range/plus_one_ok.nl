fn at(a: ref<read,Array<u8,8>>, off: usize, i: usize) -> u8 { if (i < usize(7)) { read(element(array_span(a), i + usize(1))) } else { u8(0) } }
fn main() -> unit { let t = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)}; let r = loan_read(t) { |p| at(p, usize(2), usize(3)) }; assert(r == u8(5)); unit }
