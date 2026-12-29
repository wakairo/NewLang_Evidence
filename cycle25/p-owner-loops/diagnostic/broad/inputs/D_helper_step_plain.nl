struct Counter { life: LifetimeDomain, value: usize }
fn step(c: Counter) -> Counter {
    let Counter { life, value } = c;
    Counter { life: life, value: usize(1) }
}
fn main() -> unit {
    let initial = Counter { life: lifetime_domain(), value: usize(0) };
    let final = loop (state = initial, i = usize(0)) {
        if (i < usize(3)) { continue(step(state), i + usize(1)); }
        else { break state; }
    };
    let Counter { life, value } = final;
    finalize_domain(life)
}
