struct Counter { life: LifetimeDomain, value: usize }
fn step(c: Counter) -> Counter {
    let Counter { life, value } = c;
    if (value < usize(100)) { Counter { life: life, value: value + usize(1) } } else { Counter { life: life, value: value } }
}
fn main() -> unit {
    let initial = Counter { life: lifetime_domain(), value: usize(0) };
    let final = loop (state = initial) {
        let v = state@value;
        if (v < usize(3)) { continue(step(state)); }
        else { break state; }
    };
    let Counter { life, value } = final;
    finalize_domain(life)
}
