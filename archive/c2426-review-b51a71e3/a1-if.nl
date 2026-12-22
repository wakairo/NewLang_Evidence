fn f(c: bool) -> u8 { let x = if (c) { match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); u8(4) } } } else { return u8(0); };  x }
fn main() -> unit { let x = f(true); assert(x == u8(4)); unit }
