fn main() -> unit {
    let r = loop (a = lifetime_domain(), b = lifetime_domain(), i = u8(0)) {
        if (i < u8(4)) { continue(b, a, i + u8(1)); } else { finalize_domain(a); finalize_domain(b); break i; };
    };
    assert(r == u8(4))
}
