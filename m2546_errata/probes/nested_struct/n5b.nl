struct T { x: u32, z: u8 }
struct S { t: T, n: u8 }
fn g(s: ref<read,S>) -> u32 { let k = s@t; read(k@x) }
fn main() -> unit { unit }
