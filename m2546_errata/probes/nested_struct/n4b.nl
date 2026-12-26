struct T { x: u32, z: u8 }
struct S { t: T, n: u8 }
fn h(t: ref<read,T>) -> u32 { read(t@x) }
fn g(s: ref<read,S>) -> u32 { h(s@t) }
fn main() -> unit { unit }
