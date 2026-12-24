struct Kept { life: LifetimeDomain }
fn main() -> unit {
    let d = lifetime_domain();
    let k = Kept { life: d };
    let Kept { life } = k;
    finalize_domain(life);
    unit
}
