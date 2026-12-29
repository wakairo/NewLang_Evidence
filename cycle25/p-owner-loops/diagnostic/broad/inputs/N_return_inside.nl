struct Counter { life: LifetimeDomain, value: usize }
fn run(n: usize) -> usize {
    let s0 = Counter { life: lifetime_domain(), value: usize(0) };
    let final = loop (s = s0, i = usize(0)) {
        let Counter { life, value } = s;
        if (i == usize(7)) { finalize_domain(life); return usize(7); } else {};
        if (i < n) { continue(Counter { life: life, value: i }, i + usize(1)); }
        else { break Counter { life: life, value: value }; }
    };
    let Counter { life, value } = final;
    finalize_domain(life);
    value
}
fn main() -> unit { let r = run(usize(9)); assert(r == usize(7)) }
