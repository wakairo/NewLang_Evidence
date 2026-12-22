fn two(a: ref<write,u8>, b: ref<write,u8>) -> u8 { let o = replace(a, u8(200)); read(b) }
fn main() -> unit { let x = u8(1); let v = loan_write(x) { |p| two(p, p) }; assert(v == u8(200)); unit }
