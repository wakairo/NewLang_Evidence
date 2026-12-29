struct Carry { phase: u8, domain: LifetimeDomain }
fn main() -> unit {
    let start = Carry { phase: u8(7), domain: lifetime_domain() };
    loop (n = usize(1), slot = start) {
        let current = slot@phase;
        assert(current == u8(7));
        continue(n, slot);
    }
}
