fn echo(life: LifetimeDomain) -> LifetimeDomain { life }
fn main() -> unit {
    let d = lifetime_domain();
    let e = echo(d);
    finalize_domain(e);
    unit
}
