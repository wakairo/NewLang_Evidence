struct Counter { life: LifetimeDomain, value: usize }
fn main() -> unit {
    let initial = Counter { life: lifetime_domain(), value: usize(0) };
    let final = loop (state = initial, i = usize(0)) {
        if (i < usize(3)) {
            if (i == usize(1)) { continue(state, i + usize(1)); }
            else {
                let Counter { life, value } = state;
                continue(Counter { life: life, value: usize(1) }, i + usize(1)); }
        }
        else { break state; }
    };
    let Counter { life, value } = final;
    finalize_domain(life)
}
