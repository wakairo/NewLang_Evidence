struct P { a: u8, b: u8 }
fn f(p: P) -> u8 { assert(p@b < u8(5)); if (p@b < u8(9)) { u8(0) } else { u8(1) + p@b } }
fn main() -> unit { unit }
