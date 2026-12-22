fn f(c: bool, d: bool) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; if (c) { if (d) { deallocate(allocation, raw); return u8(1); } else { deallocate(allocation, raw); return u8(2); } } else { deallocate(allocation, raw); return u8(3); } }, } }
fn main() -> unit { let a = f(true, false); assert(a == u8(2)); unit }
