struct T { x: u32 }
struct S { t: T, n: u8 }
fn h(t: ref<read,T>) -> u32 { read(t@x) }
fn main() -> unit { unit }
