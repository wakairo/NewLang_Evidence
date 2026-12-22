fn f(c: bool) -> u8 { let i = u8(1); let u = loan_write(i) { |w| if (c) { store(w, u8(3)) } else { unit } }; i + u8(1) }
fn main() -> unit { let z = f(true); assert(z == u8(4)); unit }
