struct Mark { hold: LifetimeDomain, digit: usize }
fn work(fast: bool) -> usize {

    let initial = Mark { hold: lifetime_domain(), digit: usize(0) };
    loop (state = initial) {
        let Mark { hold, digit } = state;
        if (digit < usize(3)) {
            let fresh = Mark { hold: hold, digit: digit + usize(1) }; finalize_domain(hold); continue(fresh);
        } else {
            finalize_domain(hold); break digit;
        }
    }
}
fn main() -> unit {
    let a = work(true);
    let b = work(false);
    assert(a == usize(3) && b == usize(3));
}
