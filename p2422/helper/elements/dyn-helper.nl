fn h(r: ref<write,u8>) -> unit { store(r, u8(9)) }
fn g(a: ref<write,Array<u8,4>>, i: usize) -> unit { if (i < usize(4)) { h(element(array_span(a), i)) } else { unit } }
fn main() -> unit { let xs = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_write(xs) { |a| g(a, usize(2)) }; let z = loan_read(xs) { |a| read(element(array_span(a), usize(2))) }; assert(z == u8(9)); unit }
