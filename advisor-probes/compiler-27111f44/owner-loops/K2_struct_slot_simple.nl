struct P { x: usize, y: usize }
struct Counter { life: LifetimeDomain, value: usize }
fn main() -> unit {
    let s0 = Counter { life: lifetime_domain(), value: usize(0) };
    let final = loop (s = s0, p = P { x: usize(0), y: usize(0) }) {
        let Counter { life, value } = s;
        if (p@x < usize(3)) { continue(Counter { life: life, value: usize(1) }, P { x: p@x + usize(1), y: usize(2) }); }
        else { break Counter { life: life, value: value }; }
    };
    let Counter { life, value } = final;
    finalize_domain(life)
}
