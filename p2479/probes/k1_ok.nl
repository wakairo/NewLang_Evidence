struct Kept { life: LifetimeDomain, seen: u8 }
fn main() -> unit {
    let life = lifetime_domain();
    let k = Kept { life: life, seen: u8(3) };
    let Kept { life, seen } = k;
    assert(seen == u8(3));
    finalize_domain(life)
}
