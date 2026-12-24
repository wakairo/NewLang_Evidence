struct Kept { life: LifetimeDomain, seen: u8 }
fn e(k: Kept) -> u8 { let Kept { life, seen } = k; finalize_domain(life); seen }
fn main() -> unit { let r = loop (i = u8(0)) { if (i < u8(3)) { let z = e(Kept { life: lifetime_domain(), seen: i }); assert(z == i); continue(i + u8(1)); } else { break i; } }; assert(r == u8(3)) }
