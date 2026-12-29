struct Counter { life: LifetimeDomain, value: usize }
fn run(n: usize) -> unit {
    let s0 = Counter { life: lifetime_domain(), value: usize(0) };
    let final = loop (s = s0, i = usize(0)) {
        let Counter { life, value } = s;
        if (i < n) { continue(Counter { life: life, value: i }, i + usize(1)); }
        else { break Counter { life: life, value: value }; }
    };
    let Counter { life, value } = final;
    finalize_domain(life)
}
fn main() -> unit {
    loop (k = usize(0)) { if (k < usize(3)) { run(k); continue(k + usize(1)); } else { break unit; } }
}
