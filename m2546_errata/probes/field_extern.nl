struct S { extern: u8 }
fn main() -> unit { let s = S { extern: u8(3) }; let x = s@extern; assert(x == u8(3)) }
