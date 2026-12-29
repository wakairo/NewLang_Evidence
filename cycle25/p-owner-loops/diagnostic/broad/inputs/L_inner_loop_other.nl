struct Counter { life: LifetimeDomain, value: usize }
fn main() -> unit {
    let s0 = Counter { life: lifetime_domain(), value: usize(0) };
    let final = loop (s = s0, i = usize(0)) {
        let Counter { life, value } = s;
        if (i < usize(3)) {
            let t = loop (k = usize(0)) { if (k < usize(4)) { continue(k + usize(1)); } else { break k; } };
            continue(Counter { life: life, value: t }, i + usize(1)); }
        else { break Counter { life: life, value: value }; }
    };
    let Counter { life, value } = final;
    finalize_domain(life)
}
