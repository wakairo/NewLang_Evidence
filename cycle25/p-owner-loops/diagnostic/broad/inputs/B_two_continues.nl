struct Counter { life: LifetimeDomain, value: usize }
fn main() -> unit {
    let initial = Counter { life: lifetime_domain(), value: usize(0) };
    let final = loop (state = initial, i = usize(0)) {
        let Counter { life, value } = state;
        if (i < usize(3)) {
            if (value == usize(1)) { continue(Counter { life: life, value: usize(5) }, i + usize(1)); }
            else { continue(Counter { life: life, value: usize(1) }, i + usize(1)); }
        }
        else { break Counter { life: life, value: usize(3) }; }
    };
    let Counter { life, value } = final;
    finalize_domain(life)
}
