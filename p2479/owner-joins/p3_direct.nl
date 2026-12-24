
fn main() -> unit { let a = lifetime_domain(); let b = lifetime_domain(); let c = match try_allocate_one<u16>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); true }, }; let q = if (c) { finalize_domain(b); a } else { finalize_domain(a); b }; finalize_domain(q) }
