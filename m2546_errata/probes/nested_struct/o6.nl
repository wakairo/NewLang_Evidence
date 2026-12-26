struct T { x: u32 }
struct S { t: T, n: u8 }
fn h(t: ref<read,T>) -> u32 { let v = read(t); v@x }
fn main() -> unit { unit }
