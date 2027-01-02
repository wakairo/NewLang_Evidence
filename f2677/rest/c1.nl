fn bump(n: ref<write,u8>, x: u8) -> u8 { store(n, x); u8(0) }
fn low(x: u8) -> u8 { x + u8(1) }
fn two(a: u8, b: u8) -> u8 { b }
export(c) fn go(nonnull n: ref<write,u8>, x: u8) -> u8 { store(n, u8(1)); two(bump(n, x), low(read(n))) }
fn main() -> unit { unit }
