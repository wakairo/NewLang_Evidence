struct Carry { phase: u8, domain: LifetimeDomain }
fn calc() -> usize {
    let start = Carry { phase: u8(7), domain: lifetime_domain() };
    loop (slot = start, n = usize(0)) {
        if (n < usize(2)) {
            continue(slot, n + usize(1));
        } else {
            let Carry { phase, domain } = slot;
            assert(phase == u8(7));
            finalize_domain(domain);
            return usize(132);
        }
    }
}
fn main() -> unit { let returned = calc(); assert(returned == usize(132)); }
