struct Carry { phase: usize, domain: LifetimeDomain }
fn calc() -> usize {
    let start = Carry { phase: usize(7), domain: lifetime_domain() };
    loop (slot = start) {
        let Carry { phase, domain } = slot;
        if (phase < usize(2)) {
            continue(Carry { phase: usize(112), domain: domain }, n + usize(1));
        } else {
            assert(phase == usize(2));
            finalize_domain(domain);
            return usize(132);
        }
    }
}
fn main() -> unit { let returned = calc(); assert(returned == usize(132)); }
