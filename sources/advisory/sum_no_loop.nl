sum Position { Empty, Held(LifetimeDomain), }

fn main() -> unit {
    let initial = Position::Held(lifetime_domain());
    match initial {
        Empty => { unit },
        Held(life) => { finalize_domain(life) },
    }
}
