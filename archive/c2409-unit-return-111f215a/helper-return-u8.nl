fn f(c: bool) -> u8 { match try_allocate_one<u8>() { None => { u8(3) }, Some(block) => {
 let OneBacking { allocation, raw } = block; deallocate(allocation, raw);
 if (c) {  return u8(1); } else {  u8(2) } }, } }
fn main() -> unit { let a = f(true); assert(a == u8(1)); let b = f(false); assert(b == u8(2)); unit }