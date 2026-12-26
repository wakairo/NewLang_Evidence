struct S { c: u8 }
fn main() -> unit { let s = S { c: u8(3) }; let x = s@c; assert(x == u8(3)) }
