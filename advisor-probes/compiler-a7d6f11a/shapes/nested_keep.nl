struct Counter { life: LifetimeDomain, value: usize }
fn main() -> unit {
    let n = loop (k = usize(0)) {
        if (k >= usize(2)) { break k; } else {};
        let initial = Counter { life: lifetime_domain(), value: usize(0) };
        let final = loop (state = initial, i = usize(0)) {
            if (i < usize(3)) { continue(state, i + usize(1)); }
            else { break state; }
        };
        let Counter { life, value } = final;
        finalize_domain(life);
        continue(k + usize(1));
    };
    assert(n == usize(2))
}
