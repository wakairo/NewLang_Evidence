sum Pass { Empty, Left(LifetimeDomain), Right(LifetimeDomain), }
fn main() -> unit {
    let a = lifetime_domain();
    let ticket = Pass::Left(a);
    match ticket {
        Empty => { unit },
        Left(here) => { finalize_domain(here) },
        Right(other) => { finalize_domain(other) },
        Right(pair) => { finalize_domain(pair) },
    }
}
