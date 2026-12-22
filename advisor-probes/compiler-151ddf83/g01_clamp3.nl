fn clamp(x: u8, lo: u8, hi: u8) -> u8 { if (x < lo) { lo } else { if (hi < x) { hi } else { x } } }
fn main() -> unit { let z = clamp(u8(200), u8(3), u8(10)); assert(z == u8(10)); unit }
