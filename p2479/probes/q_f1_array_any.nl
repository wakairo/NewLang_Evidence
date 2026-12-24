struct Kept { life: LifetimeDomain, seen: u8 }
fn main() -> unit { let a = Array<Kept, 1> [ Kept { life: lifetime_domain(), seen: u8(1) } ]; unit }
