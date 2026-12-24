
fn main() -> unit { let d = lifetime_domain(); let q = match try_allocate_one<u16>() { None => { d }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); d }, }; finalize_domain(q) }
