struct Kept { life: LifetimeDomain, seen: u8 }
fn main() -> unit { let o = Option<Kept>::Some(Kept { life: lifetime_domain(), seen: u8(1) }); match o { None => { unit }, Some(k) => { let Kept { life, seen } = k; finalize_domain(life) }, } }
