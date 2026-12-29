struct Counter { life: LifetimeDomain, value: usize }
fn main() -> unit {
    let c = Counter { life: lifetime_domain(), value: usize(18446744073709551615) };
    let Counter { life, value } = c;
    let result = value + usize(1);
    assert(result == usize(0));
    finalize_domain(life)
}
