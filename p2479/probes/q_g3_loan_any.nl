struct Kept { life: LifetimeDomain, seen: u8 }
fn main() -> unit { let k = Kept { life: lifetime_domain(), seen: u8(4) }; let s = loan_read(k) { |r| read(r@seen) }; assert(s == u8(4)); let Kept { life, seen } = k; finalize_domain(life) }
