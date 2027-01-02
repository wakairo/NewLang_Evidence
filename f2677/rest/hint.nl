fn bump(n: ref<write,u8>, x: u8) -> u8 { store(n, x); u8(0) }
fn two(a: u8, b: u8) -> u8 { b }
export(c) fn go(nonnull n: ref<write,u8>, x: u8) -> u8 { store(n, u8(1)); let part = read(n); assert(part <= u8(254)); two(bump(n, x), part + u8(1)) }
export(c) fn as_written(nonnull n: ref<write,u8>, x: u8) -> u8 { store(n, u8(1)); two(bump(n, x), { let v = read(n); assert(v <= u8(254)); v + u8(1) }) }
fn main() -> unit { unit }
