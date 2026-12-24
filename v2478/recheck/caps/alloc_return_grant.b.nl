struct S { n: u32 }
fn grab() -> Option<OneBacking> { match try_allocate_one<S>() { None => { Option<OneBacking>::None }, Some(g) => { Option<OneBacking>::Some(g) }, } }
fn main() -> unit { match grab() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, } }
