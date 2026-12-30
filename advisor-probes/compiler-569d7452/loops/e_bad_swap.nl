struct O { a: LifetimeDomain, b: LifetimeDomain }
fn main() -> unit {
    let o = loop (o = O { a: lifetime_domain(), b: lifetime_domain() }, i = u8(0)) {
        if (i < u8(3)) { let O { a, b } = o; continue(O { a: b, b: a }, i + u8(1)); } else { break o; };
    };
    let O { a, b } = o; finalize_domain(a); finalize_domain(b)
}
