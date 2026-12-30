fn main() -> unit {
    let d = loop (d = lifetime_domain(), i = u8(0)) {
        if (i < u8(3)) { finalize_domain(d); continue(lifetime_domain(), i + u8(1)); } else { break d; };
    };
    finalize_domain(d)
}
