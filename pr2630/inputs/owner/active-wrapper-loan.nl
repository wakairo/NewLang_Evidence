struct Mark { hold: LifetimeDomain, digit: usize }
fn main() -> unit {
    let start = Mark { hold: lifetime_domain(), digit: usize(0) };
    let n = loop (current = start) {
        loan_read(current@digit) { |r|
            let Mark { hold, digit } = current;
            let seen = read(r);
            if (seen < usize(2)) {
                continue(Mark { hold: hold, digit: digit + usize(1) });
            } else {
                finalize_domain(hold);
                break digit;
            }
        }
    };
    assert(n == usize(2));
}
