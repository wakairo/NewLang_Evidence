sum Pass { Empty, Left(LifetimeDomain), Right(LifetimeDomain), }
fn end_pass(t: Pass) -> unit {
    match t {
        Empty => { unit },
        Left(a) => { finalize_domain(a) },
        Right(b) => { finalize_domain(b) },
    }
}
fn main() -> unit {
    end_pass(Pass::Left(lifetime_domain()));
    end_pass(Pass::Right(lifetime_domain()));
    end_pass(Pass::Empty)
}
