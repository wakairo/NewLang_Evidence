struct Counter { life: LifetimeDomain, value: usize }
fn run(initial: Counter) -> Counter {
    loop (state = initial) {
        let Counter { life, value } = state;
        if (value < usize(3)) { continue(Counter { life: life, value: value + usize(1) }); }
        else { break Counter { life: life, value: value }; }
    }
}
fn main() -> unit {
    let final = run(Counter { life: lifetime_domain(), value: usize(0) });
    let Counter { life, value } = final;
    finalize_domain(life)
}
