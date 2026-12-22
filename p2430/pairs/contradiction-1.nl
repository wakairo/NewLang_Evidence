struct P { a: u8, b: u8 }
fn f(p: P) -> u8 { assert(p@b < p@b); if (u8(254) < p@b) { u8(1) + p@b } else { u8(0) } }
fn main() -> unit { unit }
