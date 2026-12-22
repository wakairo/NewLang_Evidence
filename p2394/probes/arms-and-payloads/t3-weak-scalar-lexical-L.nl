fn h(p: ref<read,u8>) -> u8 { read(p) }
fn main() -> unit { let x = u8(5); let y = loan_write(x) { |p| h(p) }; assert(y == u8(5)); unit }
