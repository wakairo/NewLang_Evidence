struct T { x: u32 }
struct S { t: T, n: u8 }
fn g(s: ref<read,S>) -> u32 { read(s@t@x) }
fn main() -> unit { unit }
