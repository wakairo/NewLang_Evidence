export(c) fn go(nonnull n: ref<write,u8>, c: bool, x: u8) -> u8 { store(n, u8(1)); let k = if (c) { u8(9) } else { u8(100) }; store(n, x); let r = read(n); k + r }
fn main() -> unit { unit }
