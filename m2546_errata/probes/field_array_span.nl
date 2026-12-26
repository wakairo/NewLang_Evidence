struct S { array_span: u8 }
fn main() -> unit { let s = S { array_span: u8(3) }; let x = s@array_span; assert(x == u8(3)) }
