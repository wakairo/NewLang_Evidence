fn bump(n: ref<write,u8>, x: u8) -> bool { store(n, x); true }
export(c) fn go(nonnull n: ref<write,u8>, x: u8) -> u8 { store(n, u8(1)); if (bump(n, x) && read(n) + u8(1) > u8(3)) { u8(1) } else { u8(0) } }
fn main() -> unit { unit }
