fn f(release_heap: u8) -> u8 { release_heap }
fn main() -> unit { let release_heap = u8(3); let x = f(release_heap); assert(x == u8(3)) }
