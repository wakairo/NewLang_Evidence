struct Carry { phase: u8, domain: LifetimeDomain }
fn main() -> unit {
    let outside = lifetime_domain();
    let init = Carry { phase: u8(0), domain: lifetime_domain() };
    let result = loop (slot = init, i = usize(0)) {
        let Carry { phase, domain } = slot;
        if (i == usize(0)) {
            continue(Carry { phase: u8(1), domain: domain }, usize(1));
        } else {
            if (i == usize(1)) {
                finalize_domain(outside);
                continue(Carry { phase: u8(2), domain: domain }, usize(2));
            } else {
                break Carry { phase: phase, domain: domain };
            }
        }
    };
    let Carry { phase, domain } = result;
    finalize_domain(domain);
    finalize_domain(outside)
}
