struct S { type: u8 }
fn main() -> unit { let s = S { type: u8(3) }; let x = s@type; assert(x == u8(3)) }
