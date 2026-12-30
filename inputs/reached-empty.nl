sum Pass { Empty, Left(LifetimeDomain), Right(LifetimeDomain), }
fn main() -> unit {
    let ticket = Pass::Empty;
    match ticket {
        Empty => { unit },
        Left(here) => { finalize_domain(here) },
        Right(other) => { finalize_domain(other) },
    }
}
