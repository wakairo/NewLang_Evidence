fn f(p: ref<write,u8>) -> unit { store(p, u8(1)); unit }
fn main() -> unit { let p = u8(0); loan_write(p) { |x| f(x) }; unit }
