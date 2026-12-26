struct S { cstr: u8 }
fn main() -> unit { let s = S { cstr: u8(3) }; let x = s@cstr; assert(x == u8(3)) }
