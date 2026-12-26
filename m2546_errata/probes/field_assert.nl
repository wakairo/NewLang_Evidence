struct S { a: u8 }
fn main() -> unit { let s = S { a: u8(1) }; assert(s@a == u8(1)) }
