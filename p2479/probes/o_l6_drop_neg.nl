struct Kept { life: LifetimeDomain, seen: u8 }
fn lose(k: Kept) -> unit { unit }
fn main() -> unit { lose(Kept { life: lifetime_domain(), seen: u8(1) }) }
