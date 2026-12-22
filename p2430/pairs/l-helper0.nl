fn h() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, } }
fn main() -> unit { loop (i = usize(0)) { if (i < usize(0)) { h();  continue(i + usize(1)); } else { break unit; } } }
