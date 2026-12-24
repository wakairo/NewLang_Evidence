struct L { d: LifetimeDomain, n: u8 }
fn f(p: L) -> L { match try_allocate_one<u16>() { None => { p }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); p }, } }
fn main() -> unit { let L { d, n } = f(L { d: lifetime_domain(), n: u8(3) }); finalize_domain(d) }
