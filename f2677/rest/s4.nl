struct S { k: u8 }
fn f(a: u8, s: S) -> u8 { { let S { k: a } = s; a + u8(100) } }
export(c) fn go(x: u8) -> u8 { f(u8(1), S { k: x }) }
fn main() -> unit { unit }
