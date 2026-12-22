fn f(c: bool) -> unit { match try_allocate_one<u8>() { None => { unit }, Some(block) => {
 let OneBacking { allocation, raw } = block; 
 if (c) { deallocate(allocation, raw); return unit; } else { deallocate(allocation, raw); unit } }, } }
fn main() -> unit { f(true); f(false) }