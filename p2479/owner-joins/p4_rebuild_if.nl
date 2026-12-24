struct L { d: LifetimeDomain, n: u8 }
fn f(p: L, c: bool) -> L { let L { d, n } = p; if (c) { L { d: d, n: u8(1) } } else { L { d: d, n: u8(2) } } }
fn main() -> unit { let L { d, n } = f(L { d: lifetime_domain(), n: u8(3) }, true); finalize_domain(d) }
