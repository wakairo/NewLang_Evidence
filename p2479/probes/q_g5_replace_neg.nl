struct Kept { life: LifetimeDomain, seen: u8 }
fn main() -> unit { let k = Kept { life: lifetime_domain(), seen: u8(4) }; let d = loan_write(k) { |r| replace(r@life, lifetime_domain()) }; finalize_domain(d); let Kept { life, seen } = k; finalize_domain(life) }
