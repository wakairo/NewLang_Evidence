fn release_heap(a: u8) -> u8 { a }
fn main() -> unit { let x = release_heap(u8(3)); assert(x == u8(3)) }
