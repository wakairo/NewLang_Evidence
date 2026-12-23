fn g(c: bool) -> unit { let x = u8(1); let y = u8(255); if (c) { loan_write(x) { |a| loan_write(y) { |b| swap(a, b) } }; unit } else { unit }; let z = x + u8(1); assert(z == u8(2)); unit }
fn main() -> unit { g(true); unit }
