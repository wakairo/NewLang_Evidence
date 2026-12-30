struct O { a: LifetimeDomain }
struct P { x: u8, y: bool }
fn main() -> unit {
    let n = loop (p = O { a: lifetime_domain() }, q = O { a: lifetime_domain() }, r = lifetime_domain(), s = P { x: u8(0), y: true }) {
        if (s@x < u8(3)) { let O { a } = q; continue(p, O { a: a }, r, P { x: s@x + u8(1), y: false }); } else {
            let O { a } = p; finalize_domain(a); let O { a: b } = q; finalize_domain(b); finalize_domain(r); break s@x; };
    };
    assert(n == u8(3))
}
