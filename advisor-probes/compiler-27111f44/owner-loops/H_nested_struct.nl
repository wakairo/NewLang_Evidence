struct In { life: LifetimeDomain }
struct Out { inner: In, value: usize }
fn main() -> unit {
    let s0 = Out { inner: In { life: lifetime_domain() }, value: usize(0) };
    let final = loop (s = s0, i = usize(0)) {
        let Out { inner, value } = s;
        if (i < usize(3)) { continue(Out { inner: inner, value: i }, i + usize(1)); }
        else { break Out { inner: inner, value: i }; }
    };
    let Out { inner, value } = final;
    let In { life } = inner;
    finalize_domain(life)
}
