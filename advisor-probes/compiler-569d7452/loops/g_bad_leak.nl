struct O { a: LifetimeDomain, b: LifetimeDomain }
fn main() -> unit {
    let r = loop (o = O { a: lifetime_domain(), b: lifetime_domain() }, i = u8(0)) {
        if (i < u8(3)) { let O { a, b } = o; continue(O { a: a, b: b }, i + u8(1)); } else { let O { a, b } = o; finalize_domain(a); break i; };
    };
}
