struct Own { d: LifetimeDomain, k: u8 }
fn f() -> unit { let o = Own { d: lifetime_domain(), k: u8(1) }; let z = o@k; let Own { d, k } = o; finalize_domain(d) }
