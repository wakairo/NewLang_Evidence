struct L { d: LifetimeDomain, n: u8 }
fn f(p: L, c: bool) -> L { if (c) { let L { d, n } = p; return L { d: d, n: u8(1) }; } else { unit }; p }
fn main() -> unit { let L { d, n } = f(L { d: lifetime_domain(), n: u8(3) }, true); finalize_domain(d) }
