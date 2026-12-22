fn f() -> u8 { let x = match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { u8(4) } };  x }
fn main() -> unit { let x = f(); assert(x == u8(4)); unit }
