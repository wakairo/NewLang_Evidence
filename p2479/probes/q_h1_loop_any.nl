struct Kept { life: LifetimeDomain, seen: u8 }
fn main() -> unit { let k = Kept { life: lifetime_domain(), seen: u8(4) }; let r = loop (i = u8(0), q = k) { if (i < u8(3)) { continue(i + u8(1), q); } else { break q; } }; let Kept { life, seen } = r; finalize_domain(life) }
