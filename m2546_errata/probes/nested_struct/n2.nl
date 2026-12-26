struct T { x: u32 }
struct S { t: T, n: u8 }
fn main() -> unit { let s = S { t: T { x: u32(1) }, n: u8(0) }; let k = s@t; let v = k@x; assert(v == u32(1)) }
