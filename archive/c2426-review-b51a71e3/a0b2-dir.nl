fn f() -> u8 { let x = { u8(4) }; let y = match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); u8(1) } }; let z = match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); u8(1) } }; x }
fn main() -> unit { let x = f(); assert(x == u8(4)); unit }
