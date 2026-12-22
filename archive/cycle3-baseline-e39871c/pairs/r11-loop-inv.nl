fn f(x: u8) -> u8 { if (x < u8(9)) { let s = u8(0); loop (i = usize(0)) { if (i < usize(2)) { let y = x + u8(1); continue(i + usize(1)); } else { break unit; } }; x + u8(1) } else { u8(10) } }
fn main() -> unit { let q = f(u8(3)); assert(q == u8(4)); unit }
