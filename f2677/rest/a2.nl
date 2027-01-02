fn f(a: u8, n: ref<write,u8>) -> u8 { store(n, u8(200)); a + read(n) }
export(c) fn go(nonnull n: ref<write,u8>) -> u8 { store(n, u8(1)); f(u8(100), n) }
fn main() -> unit { unit }
