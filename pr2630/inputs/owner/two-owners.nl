struct Mark { one: LifetimeDomain, two: LifetimeDomain, digit: usize }
fn main() -> unit {
    let start = Mark { one: lifetime_domain(), two: lifetime_domain(), digit: usize(0) };
    let n = loop (current = start) {
        let Mark { one, two, digit } = current;
        if (digit < usize(2)) {
            continue(Mark { one: one, two: two, digit: digit + usize(1) });
        } else {
            finalize_domain(one);
            finalize_domain(two);
            break digit;
        }
    };
    assert(n == usize(2));
}
