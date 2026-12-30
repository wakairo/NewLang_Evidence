sum T { Vacant, Held(LifetimeDomain), }
fn main() -> unit {
    let t = loop (t = T::Held(lifetime_domain()), i = u8(0)) {
        if (i < u8(3)) { match t { Vacant => { continue(T::Vacant, i + u8(1)); }, Held(d) => { finalize_domain(d); continue(T::Vacant, i + u8(1)); }, } } else { break t; };
    };
    match t { Vacant => { unit }, Held(d) => { finalize_domain(d) }, }
}
