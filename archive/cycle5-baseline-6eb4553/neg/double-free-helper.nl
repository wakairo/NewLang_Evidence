fn h() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(g0) => { let OneBacking { allocation, raw } = g0; deallocate(allocation, raw); deallocate(allocation, raw); unit }, } }
fn main() -> unit { loop (i = usize(0)) { if (i < usize(3)) { h(); continue(i + usize(1)); } else { break unit; } } }
