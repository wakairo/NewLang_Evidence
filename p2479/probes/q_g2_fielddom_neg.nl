struct Kept { life: LifetimeDomain, seen: u8 }
fn main() -> unit { let k = Kept { life: lifetime_domain(), seen: u8(4) }; let l = k@life; finalize_domain(l); let Kept { life, seen } = k; finalize_domain(life) }
