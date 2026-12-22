fn f(w: ref<write,u8>) -> u8 { read(w) }
fn main() -> unit { let x = u8(3); let a = loan_write(x) { |w| f(w) }; assert(a == u8(3)); unit }
