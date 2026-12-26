struct T { x: u32 }
struct S { t: T, n: u8 }
fn main() -> unit { let s = S { t: T { x: u32(1) }, n: u8(0) }; let v = s@t@x; assert(v == u32(1)) }
