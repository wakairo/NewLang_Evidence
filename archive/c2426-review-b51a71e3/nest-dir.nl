fn f() -> u8 { let x = match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; let q = match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); u8(4) } }; deallocate(allocation, raw); q } };  x }
fn main() -> unit { let x = f(); assert(x == u8(4)); unit }
