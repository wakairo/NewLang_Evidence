struct S { n: u32 }
fn grab() -> Option<OneBacking> { try_allocate_one<S>() }
fn main() -> unit { match grab() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, } }
