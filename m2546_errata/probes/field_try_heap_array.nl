struct S { try_heap_array: u8 }
fn main() -> unit { let s = S { try_heap_array: u8(3) }; let x = s@try_heap_array; assert(x == u8(3)) }
