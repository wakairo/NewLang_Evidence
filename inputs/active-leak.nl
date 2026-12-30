sum Pass { Empty, Left(LifetimeDomain), Right(LifetimeDomain), }
fn main() -> unit {
    let a = lifetime_domain();
    let ticket = Pass::Left(a);
    match ticket {
        Empty => { unit },
        Left(here) => { unit },
        Right(other) => { finalize_domain(other) },
    }
}
