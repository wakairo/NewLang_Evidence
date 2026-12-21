fn g(a: u8) -> u8 { let r = u32(a) % u32(7); let copy = r; u8(copy) }
fn main() -> unit { assert(g(u8(255)) == u8(3)); unit }
