fn f(c: bool) -> unit { match try_allocate_one<u8>() { None => { unit }, Some(block) => {
 let OneBacking { allocation, raw } = block; deallocate(allocation, raw);
 if (c) {  return unit; } else {  return unit; } }, } }
fn main() -> unit { f(true); f(false) }