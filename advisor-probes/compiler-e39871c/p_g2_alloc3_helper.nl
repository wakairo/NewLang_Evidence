fn one() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(a) => { let OneBacking { allocation, raw } = a; deallocate(allocation, raw); unit }, } }
fn main() -> unit { one(); one(); one(); one(); unit }
