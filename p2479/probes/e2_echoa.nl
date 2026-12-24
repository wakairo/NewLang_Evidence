fn echo(a: Allocation) -> Allocation { a }
fn main() -> unit { match try_allocate_one<u16>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let b = echo(allocation); deallocate(b, raw) }, } }
