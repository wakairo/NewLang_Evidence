fn h(a: ref<write,u8>, x: u8) -> u8 { if (x == u8(5)) { store(a, x); return x; } else { unit }; store(a, u8(1)); u8(0) }
fn main() -> unit { let p = u8(1); loan_write(p) { |a| { let z = h(a, u8(9)); unit } }; unit }
