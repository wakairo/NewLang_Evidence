struct Kept { life: LifetimeDomain, seen: u8 }
fn main() -> unit { let k = Kept { life: lifetime_domain(), seen: u8(4) }; loan_write(k) { |r| store(r@seen, u8(5)) }; let Kept { life, seen } = k; assert(seen == u8(5)); finalize_domain(life) }
