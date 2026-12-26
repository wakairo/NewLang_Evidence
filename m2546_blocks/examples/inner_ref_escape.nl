fn g(r: ref<read,u8>) -> u8 { read(r) }
fn main() -> unit { let x = g({ let a = u8(1); loan_read(a) { |r| r } }); unit }
