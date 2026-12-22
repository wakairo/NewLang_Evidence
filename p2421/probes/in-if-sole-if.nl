fn f(v: u8) -> u8 { if (v == u8(4)) { if (v == u8(4)) { match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); v }, } } else { return v; } } else { u8(0) } }
fn main() -> unit { let x = f(u8(4)); assert(x == u8(4)); let y = f(u8(5)); unit }
