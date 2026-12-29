struct P { x: usize, y: usize }
struct Out { life: LifetimeDomain, p: P }
fn main() -> unit {
    let s0 = Out { life: lifetime_domain(), p: P { x: usize(0), y: usize(1) } };
    let final = loop (s = s0, i = usize(0)) {
        let Out { life, p } = s;
        if (i < usize(3)) { continue(Out { life: life, p: P { x: i, y: i } }, i + usize(1)); }
        else { break Out { life: life, p: p }; }
    };
    let Out { life, p } = final;
    finalize_domain(life)
}
