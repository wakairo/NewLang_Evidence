fn f(c: bool, a: u8) -> u8 { if (c) { a } else { u8(7) } + u8(1) }
fn main() -> unit { assert(f(true, u8(3)) == u8(4)); assert(f(false, u8(3)) == u8(8)); unit }
