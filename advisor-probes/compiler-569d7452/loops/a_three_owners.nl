struct O { a: LifetimeDomain, b: LifetimeDomain, c: LifetimeDomain }
fn main() -> unit {
    let o = loop (o = O { a: lifetime_domain(), b: lifetime_domain(), c: lifetime_domain() }, i = u8(0)) {
        if (i < u8(3)) { let O { a, b, c } = o; continue(O { a: a, b: b, c: c }, i + u8(1)); } else { break o; };
    };
    let O { a, b, c } = o; finalize_domain(a); finalize_domain(b); finalize_domain(c)
}
