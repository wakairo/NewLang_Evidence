struct Mark { hold: LifetimeDomain, digit: usize }
fn work(fast: bool) -> usize {
    let other = lifetime_domain();
    let initial = Mark { hold: lifetime_domain(), digit: usize(0) };
    loop (state = initial) {
        let Mark { hold, digit } = state;
        if (digit < usize(3)) {
            if (fast) { finalize_domain(other); } else { unit }; continue(Mark { hold: hold, digit: digit + usize(1) });
        } else {
            finalize_domain(hold); finalize_domain(other); break digit;
        }
    }
}
fn main() -> unit {
    let a = work(true);
    let b = work(false);
    assert(a == usize(3) && b == usize(3));
}
