struct Kept { life: LifetimeDomain, seen: u8 }
fn f(c: bool) -> u8 { let k = if (c) { return u8(1); } else { Kept { life: lifetime_domain(), seen: u8(2) } }; let Kept { life, seen } = k; finalize_domain(life); seen }
fn main() -> unit { let a = f(true); let b = f(false); assert(a == u8(1)); assert(b == u8(2)) }
