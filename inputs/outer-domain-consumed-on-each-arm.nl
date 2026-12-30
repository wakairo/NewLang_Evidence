sum Pass { Empty, Left(LifetimeDomain), Right(LifetimeDomain), }
fn main() -> unit {
    let kept = lifetime_domain();
    let a = lifetime_domain();
    let ticket = Pass::Left(a);
    match ticket {
        Empty => { finalize_domain(kept) },
        Left(here) => { finalize_domain(here); finalize_domain(kept) },
        Right(other) => { finalize_domain(other); finalize_domain(kept) },
    }
}
