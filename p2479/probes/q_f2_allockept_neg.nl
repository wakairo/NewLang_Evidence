struct Kept { life: LifetimeDomain, seen: u8 }
fn main() -> unit { match try_allocate_one<Kept>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }, } }
