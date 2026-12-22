fn f(x: u8, k: usize) -> u8 { let y = if (x < u8(9)) { x } else { u8(9) }; let t = u8(1); loop (i = usize(0)) { if (i < k) { loan_write(t) { |r| store(r, x) }; continue(i + usize(1)); } else { break unit; } }; y + u8(1) }
fn main() -> unit { let r0 = f(u8(7), usize(3)); assert(r0 == u8(8)); unit }
