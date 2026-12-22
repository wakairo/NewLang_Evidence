fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(a) => { let OneBacking { allocation, raw } = a; deallocate(allocation, raw);
 match try_allocate_one<u8>() { None => { unit }, Some(b) => { let OneBacking { allocation, raw } = b; deallocate(allocation, raw);
 match try_allocate_one<u8>() { None => { unit }, Some(c) => { let OneBacking { allocation, raw } = c; deallocate(allocation, raw); unit }, } }, } }, } }
