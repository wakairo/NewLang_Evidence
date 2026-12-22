fn h(a: ref<write,Array<u8,4>>) -> u8 { loop (i = usize(0)) { if (i < usize(4)) { store(element(array_span(a), i), u8(9)); continue(i + usize(1)); } else { break u8(3); } } }
fn hh(a: ref<write,Array<u8,4>>) -> u8 { h(a) }
fn main() -> unit { let xs = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let q = loan_write(xs) { |a| hh(a) }; assert(q == u8(3)); let z = loan_read(xs) { |a| read(element(array_span(a), usize(1))) }; assert(z == u8(9)); unit }
