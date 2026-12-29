struct Packet { payload: usize, token: LifetimeDomain, updated: bool }
fn step(first: bool) -> usize {
    let opened = Packet { payload: usize(4), token: lifetime_domain(), updated: false };
    loop (state = opened) {
        let Packet { payload, token, updated } = state;
        if (!updated) {
            if (first) {
                continue(Packet { payload: usize(18446744073709551615), token: token, updated: true });
            } else {
                continue(Packet { payload: usize(12), token: token, updated: true });
            }
        } else {
            let answer = if (payload == usize(18446744073709551615)) { payload + usize(1) } else { payload };
            finalize_domain(token);
            break answer;
        }
    }
}
fn main() -> unit {
    let a = step(false);
    let b = step(true);
    assert(a == usize(13));
    assert(b == usize(18446744073709551615));
}
