fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(block) => {
 let OneBacking { allocation, raw } = block; 
 if (true) { deallocate(allocation, raw); return unit; } else { deallocate(allocation, raw); unit } }, } }