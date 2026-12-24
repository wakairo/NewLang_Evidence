struct Kept { life: LifetimeDomain, seen: u8 }
fn main() -> unit { let k = { let l = lifetime_domain(); Kept { life: l, seen: u8(1) } }; let Kept { life, seen } = k; finalize_domain(life) }
