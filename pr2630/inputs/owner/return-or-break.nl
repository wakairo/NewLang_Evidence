struct Report { token: LifetimeDomain, step: usize, payload: u8 }
fn leave(early: bool) -> u8 {
    let first = Report { token: lifetime_domain(), step: usize(0), payload: u8(25) };
    let retained = loop (each = first) {
        let Report { token, step, payload } = each;
        if (step == usize(0)) {
            let next = Report { token: token, step: usize(1), payload: u8(67) };
            continue(next);
        } else {
            if (early) {
                finalize_domain(token);
                return payload;
            } else {
                break Report { token: token, step: step, payload: u8(90) };
            }
        }
    };
    let Report { token: end, step: ran, payload: answer } = retained;
    assert(ran == usize(1));
    finalize_domain(end);
    answer
}
fn main() -> unit {
    let a = leave(true);
    let b = leave(false);
    assert(a == u8(67) && b == u8(90));
}
