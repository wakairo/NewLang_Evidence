struct Kept { life: LifetimeDomain, seen: u8 }
fn main() -> unit {
    let d = lifetime_domain();
    let k = Kept { life: d, seen: u8(1) };
    let Kept { life, seen } = k;
    assert(seen == u8(1));
    finalize_domain(life);
    unit
}
