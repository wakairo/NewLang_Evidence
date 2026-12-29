sum Holding { Empty, Held(LifetimeDomain), }
fn main() -> unit {
    let place = Holding::Empty;
    let old = loan_write(place) { |sink| replace(sink, Holding::Held(lifetime_domain())) };
    match old { Empty => { unit }, Held(life) => { finalize_domain(life) }, };
    match place { Empty => { unit }, Held(life) => { finalize_domain(life) }, }
}
