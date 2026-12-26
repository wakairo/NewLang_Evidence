struct S { list: u8 }
fn main() -> unit { let s = S { list: u8(3) }; let x = s@list; assert(x == u8(3)) }
