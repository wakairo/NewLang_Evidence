struct Travel { last: u8, clock: LifetimeDomain, turns: usize, sticky: bool }
fn journey(prefer: bool, limit: usize) -> Travel {
    let start = Travel { last: u8(13), clock: lifetime_domain(), turns: usize(0), sticky: false };
    loop (entry = start) {
        let Travel { last, clock, turns, sticky } = entry;
        if (turns < limit) {
            let next_turn = turns + usize(1);
            if (prefer && !sticky) {
                continue(Travel { last: u8(41), clock: clock, turns: next_turn, sticky: true });
            } else {
                let fresh = Travel { last: u8(86), clock: clock, turns: next_turn, sticky: sticky };
                continue(fresh);
            }
        } else {
            break Travel { last: last, clock: clock, turns: turns, sticky: sticky };
        }
    }
}
fn forwarded(prefer: bool, limit: usize) -> Travel { journey(prefer, limit) }
fn main() -> unit {
    let Travel { last: a, clock: da, turns: na, sticky: sa } = forwarded(true, usize(0));
    let Travel { last: b, clock: db, turns: nb, sticky: sb } = forwarded(true, usize(1));
    let Travel { last: c, clock: dc, turns: nc, sticky: sc } = forwarded(true, usize(4));
    let Travel { last: d, clock: dd, turns: nd, sticky: sd } = forwarded(false, usize(4));
    assert(a == u8(13) && na == usize(0) && !sa);
    assert(b == u8(41) && nb == usize(1) && sb);
    assert(c == u8(86) && nc == usize(4) && sc);
    assert(d == u8(86) && nd == usize(4) && !sd);
    finalize_domain(da);
    finalize_domain(db);
    finalize_domain(dc);
    finalize_domain(dd)
}
