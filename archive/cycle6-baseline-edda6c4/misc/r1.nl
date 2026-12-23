fn main() -> unit { let g = try_allocate_one<u8>(); match g { None => { unit }, Some(o) => { let OneBacking { allocation, raw } = o; deallocate(allocation, raw); unit }, } }
