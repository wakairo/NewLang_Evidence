struct Kept { life: LifetimeDomain, seen: u8 }
fn e(k: Kept) -> unit { let Kept { life, seen } = k; finalize_domain(life) }
fn main() -> unit { let k = Kept { life: lifetime_domain(), seen: u8(4) }; let r = loop (i = u8(0)) { if (i < u8(3)) { e(k); continue(i + u8(1)); } else { break i; } }; unit }
