struct S { copy_elements: u8 }
fn main() -> unit { let s = S { copy_elements: u8(3) }; let x = s@copy_elements; assert(x == u8(3)) }
