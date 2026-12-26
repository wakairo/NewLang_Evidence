fn try_heap_array(a: u8) -> u8 { a }
fn main() -> unit { let x = try_heap_array(u8(3)); assert(x == u8(3)) }
