fn f(x: u8) -> u8 { let r = loop (i = usize(0), v = u8(1)) { if (i < usize(3)) { continue(i + usize(1), x); } else { break v; } }; r + u8(1) }
fn main() -> unit { let z = f(u8(3)); unit }
