struct Counter { life: LifetimeDomain, value: usize }

fn main() -> unit {
    let keep = Counter { life: lifetime_domain(), value: usize(0) };
    let repeated = loop (n = usize(0)) {
        if (n < usize(3)) {
            let next = n + usize(1);
            let update = loan_write(keep) { |w| store(w@value, next) };
            continue(next);
        } else {
            break n;
        }
    };
    let Counter { life, value } = keep;
    assert(value == usize(3));
    assert(repeated == value);
    finalize_domain(life)
}
