struct Carry { phase: usize, domain: LifetimeDomain }
fn main() -> unit {
    let start = Carry { phase: usize(7), domain: lifetime_domain() };
    let result = loop (i = usize(0), slot = start, count = usize(22)) {
        let Carry { phase, domain } = slot;
        if (i == usize(0)) {
            continue(usize(1), Carry { phase: usize(38), domain: domain }, usize(37));
        } else {
            if (i == usize(1)) {
                finalize_domain(domain);
                continue(usize(2), Carry { phase: usize(39), domain: lifetime_domain() }, usize(38));
            } else {
                break Carry { phase: count, domain: domain };
            }
        }
    };
    let Carry { phase: answer, domain: last } = result;
    assert(answer == usize(38));
    finalize_domain(last)
}
