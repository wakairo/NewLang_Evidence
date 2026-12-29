struct March { life: LifetimeDomain, count: usize }
fn main() -> unit {
    let spare = u8(75);
    let k = loan_read(spare) { |view|
        let start = March { life: lifetime_domain(), count: usize(0) };
        let result = loop (work = start) {
            let March { life, count } = work;
            let seen = read(view);
            assert(seen == u8(75));
            if (count < usize(4)) {
                continue(March { life: life, count: count + usize(1) });
            } else {
                finalize_domain(life);
                break count;
            }
        };
        let still = read(view);
        assert(still == u8(75));
        result
    };
    assert(k == usize(4));
}
