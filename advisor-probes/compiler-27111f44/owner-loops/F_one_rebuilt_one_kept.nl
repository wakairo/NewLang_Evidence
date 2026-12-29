struct Counter { life: LifetimeDomain, value: usize }
fn main() -> unit {
    let a0 = Counter { life: lifetime_domain(), value: usize(0) };
    let b0 = lifetime_domain();
    let n = loop (a = a0, b = b0, i = usize(0)) {
        let Counter { life: la, value: va } = a;
        if (i < usize(3)) { continue(Counter { life: la, value: i }, b, i + usize(1)); }
        else { finalize_domain(la); finalize_domain(b); break i; }
    };
    assert(n == usize(3))
}
