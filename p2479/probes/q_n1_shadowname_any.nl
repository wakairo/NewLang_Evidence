struct Kept { life: LifetimeDomain, seen: u8 }
fn f(k: Kept) -> Kept { let Kept { life, seen } = k; let k2 = Kept { life: life, seen: seen }; k2 }
fn main() -> unit { let Kept { life, seen } = f(Kept { life: lifetime_domain(), seen: u8(1) }); finalize_domain(life) }
