sum Carrier { Held(LifetimeDomain), }
fn main() -> unit {
    let original = Carrier::Held(lifetime_domain());
    let final = loop (state = original, i = usize(0)) {
        if (i < usize(1)) { continue(state, i + usize(1)); }
        else { break state; }
    };
    match final { Held(life) => { finalize_domain(life) }, }
}
