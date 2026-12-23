fn sw(r: ref<write,u8>, s: ref<write,u8>) -> unit { swap(r, s) }
fn main() -> unit { let a = u8(1); let b = u8(2); loan_write(a) { |r| loan_write(b) { |s| sw(r, s) } }; assert(a == u8(2)); unit }
