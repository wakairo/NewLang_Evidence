sum Cargo { Held(LifetimeDomain), }
fn main() -> unit {
    let cargo = Cargo::Held(lifetime_domain());
    let count = loop (i = usize(0)) {
        if (i < usize(3)) { continue(i + usize(1)); }
        else { break i; }
    };
    assert(count == usize(3));
    match cargo {
        Held(life) => { finalize_domain(life) },
    }
}
