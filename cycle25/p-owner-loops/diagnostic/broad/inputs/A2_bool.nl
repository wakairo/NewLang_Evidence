struct C { life: LifetimeDomain, on: bool }
fn main() -> unit {
    let s0 = C { life: lifetime_domain(), on: false };
    let final = loop (s = s0, i = usize(0)) {
        let C { life, on } = s;
        if (i < usize(3)) { continue(C { life: life, on: true }, i + usize(1)); }
        else { break C { life: life, on: on }; }
    };
    let C { life, on } = final;
    finalize_domain(life)
}
