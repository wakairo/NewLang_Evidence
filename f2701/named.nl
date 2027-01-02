fn len(n: ref<write,u8>, x: u8) -> u8 { store(n, x); u8(0) }
fn two(a: u8, b: u8) -> u8 { b }
export(c) fn go(nonnull n: ref<write,u8>, x: u8) -> u8 { two(len(n, x), read(n) + u8(1)) }
fn main() -> unit { unit }
