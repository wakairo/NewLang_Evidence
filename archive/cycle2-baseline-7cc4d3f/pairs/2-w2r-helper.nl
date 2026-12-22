fn g(r: ref<read,u8>) -> u8 { read(r) }
fn f(w: ref<write,u8>) -> u8 { g(w) }
fn main() -> unit { let x = u8(3); let a = loan_write(x) { |w| f(w) }; assert(a == u8(3)); unit }
