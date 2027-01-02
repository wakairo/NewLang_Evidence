fn bump(n: ref<write,u8>, x: u8) -> u8 { store(n, x); u8(0) }
fn two(a: u8, b: u8) -> u8 { b }
export(c) fn go(nonnull n: ref<write,u8>, x: u8) -> u8 { store(n, u8(1)); two(read(n) + u8(1), two(bump(n, x), read(n) + u8(3))) }
fn main() -> unit { unit }
