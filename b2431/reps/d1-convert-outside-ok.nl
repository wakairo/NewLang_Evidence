fn small(x: usize) -> u8 { if (x < usize(256)) { u8(x) } else { u8(0) } }
fn main() -> unit { let v = small(usize(255)); assert(v == u8(255)); unit }
