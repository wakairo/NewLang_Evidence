struct Carry { phase: u8, domain: LifetimeDomain }
fn main() -> unit {
    let start = Carry { phase: u8(7), domain: lifetime_domain() };
    loop (n = usize(0), slot = start) {
        let Carry { phase, domain } = slot;
        if (n < usize(2)) {
            continue(n + usize(1), Carry { phase: u8(9), domain: domain });
        } else {
            finalize_domain(domain)
        }
    }
}
