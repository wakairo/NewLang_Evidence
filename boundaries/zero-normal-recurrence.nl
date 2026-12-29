struct Carry { phase: u8, domain: LifetimeDomain }
fn main() -> unit {
    let start = Carry { phase: u8(7), domain: lifetime_domain() };
    loop (n = usize(1), slot = start) {
        let Carry { phase, domain } = slot;
        continue(n, Carry { phase: u8(9), domain: domain });
    }
}
