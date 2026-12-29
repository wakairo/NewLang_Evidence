struct Counter { life: LifetimeDomain, value: usize }
fn main() -> unit {
    let initial = Counter { life: lifetime_domain(), value: usize(0) };
    let final = loop (i = usize(0), state = initial) {
        let Counter { life, value } = state;
        if (i < usize(3)) { continue(i + usize(1), Counter { life: life, value: i + usize(1) }); }
        else { break Counter { life: life, value: usize(3) }; }
    };
    let Counter { life, value } = final;
    finalize_domain(life)
}
