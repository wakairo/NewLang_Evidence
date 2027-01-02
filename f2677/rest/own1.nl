fn element(n: ref<write,u8>, x: u8) -> u8 { store(n, x); u8(1) }
fn two(a: u8, b: u8) -> u8 { b }
export(c) fn go(a: u8, nonnull n: ref<write,u8>) -> u8 { store(n, u8(3)); two(element(n, a), read(n) + u8(100)) }
fn main() -> unit { unit }
