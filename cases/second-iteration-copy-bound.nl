struct Carry { phase: usize, domain: LifetimeDomain }
fn main() -> unit {
    let start = Carry { phase: usize(7), domain: lifetime_domain() };
    let result = loop (i = usize(0), slot = start, count = usize(22)) {
        let Carry { phase, domain } = slot;
        if (i == usize(0)) {
            continue(usize(1), Carry { phase: usize(38), domain: domain }, usize(18446744073709551615));
        } else {
            break Carry { phase: count + usize(1), domain: domain };
        }
    };
    let Carry { phase: answer, domain: last } = result;
    assert(answer == usize(39));
    finalize_domain(last)
}
