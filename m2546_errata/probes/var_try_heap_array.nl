fn f(try_heap_array: u8) -> u8 { try_heap_array }
fn main() -> unit { let try_heap_array = u8(3); let x = f(try_heap_array); assert(x == u8(3)) }
