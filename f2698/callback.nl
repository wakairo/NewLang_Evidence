unchecked extern(c) fn lock_a() -> unit;
unchecked extern(c) fn step() -> unit;
unchecked extern(c) fn lock_b() -> unit;
fn g(r: ref<read,u8>) -> u8 { read(r) }
fn low(k: u8) -> u8 { assert(k < u8(4)); k + u8(1) }
export(c) fn in(nonnull r: ref<read,u8>) -> u8 { lock_b(); g(r) }
fn f() -> unit { lock_a(); step() }
export(c) fn go(k: u8) -> u8 { f(); low(k) }
fn main() -> unit { unit }
