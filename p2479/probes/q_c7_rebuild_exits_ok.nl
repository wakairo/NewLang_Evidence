struct Kept { life: LifetimeDomain, seen: u8 }
fn f(k: Kept, c: bool) -> Kept { let Kept { life, seen } = k; if (c) { return Kept { life: life, seen: u8(9) }; } else { unit }; Kept { life: life, seen: seen } }
fn main() -> unit { let Kept { life, seen } = f(Kept { life: lifetime_domain(), seen: u8(1) }, true); assert(seen == u8(9)); finalize_domain(life) }
