struct P { a: u8, b: u8 }
fn h(a: ref<write,P>, x: u8) -> u8 { if (x == u8(5)) { store(a@a, x); return x; } else { unit }; store(a@b, x); u8(0) }
fn main() -> unit { let p = P { a: u8(1), b: u8(2) }; loan_write(p) { |a| { let z = h(a, u8(9)); unit } }; unit }
