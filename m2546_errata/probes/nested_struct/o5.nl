struct T { x: u32 }
struct S { t: T, n: u8 }
fn h(t: ref<read,S>) -> u8 { read(t@n) }
fn main() -> unit { unit }
