struct S { export: u8 }
fn main() -> unit { let s = S { export: u8(3) }; let x = s@export; assert(x == u8(3)) }
