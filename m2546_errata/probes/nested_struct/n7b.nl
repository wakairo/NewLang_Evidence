struct T { x: u32, z: u8 }
struct S { t: T, n: u8 }
fn h(t: ref<read,T>) -> u32 { read(t@x) }
fn main() -> unit { let s = S { t: T { x: u32(1), z: u8(0) }, n: u8(0) }; let r = loan_read(s@t) { |w| h(w) }; assert(r == u32(1)) }
