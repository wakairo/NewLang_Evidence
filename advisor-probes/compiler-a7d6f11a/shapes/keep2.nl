fn main() -> unit {
    let first = lifetime_domain();
    let second = lifetime_domain();
    let n = loop (a = first, b = second, i = usize(0)) {
        if (i < usize(3)) { continue(a, b, i + usize(1)); }
        else { finalize_domain(a); finalize_domain(b); break i; }
    };
    assert(n == usize(3))
}
