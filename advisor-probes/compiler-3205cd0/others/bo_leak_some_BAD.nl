fn main() -> unit { let a = try_allocate_one<u32>(); match a { None => { unit }, Some(b) => { let OneBacking { allocation, raw } = b; unit }, } }
