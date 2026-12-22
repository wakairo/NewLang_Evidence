fn p(e: ref<read,u8>) -> u8 { read(e) }
fn main() -> unit { let xs = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let z = loan_read(xs) { |a| p(element(array_span(a), usize(2))) }; assert(z == u8(3)); unit }
