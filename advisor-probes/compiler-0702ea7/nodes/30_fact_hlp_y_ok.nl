fn sw(a: ref<write,u8>, b: ref<write,u8>) -> unit { swap(a, b) }
fn g(c: bool) -> unit { let x = u8(1); let y = u8(255); loan_write(x) { |a| loan_write(y) { |b| sw(a, b) } }; let z = y + u8(1); assert(z == u8(2)); unit }
fn main() -> unit { g(true); unit }
