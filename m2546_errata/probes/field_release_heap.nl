struct S { release_heap: u8 }
fn main() -> unit { let s = S { release_heap: u8(3) }; let x = s@release_heap; assert(x == u8(3)) }
