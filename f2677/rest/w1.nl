fn bump(n: ref<write,u8>, x: u8) -> u8 { store(n, x); u8(0) }
fn two(a: u8, b: u8) -> u8 { b }
export(c) fn go(nonnull n: ref<write,u8>, x: u8, c: bool) -> u8 { store(n, u8(1)); let k = if (c) { u8(9) } else { u8(100) }; two(bump(n, x), k + read(n)) }
fn main() -> unit { unit }
