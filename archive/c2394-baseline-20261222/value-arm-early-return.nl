sum Signal { Idle, Reading(u8) }
fn observe(r: Signal) -> u8 {
    match r {
        Idle => { return u8(9); },
        Reading(p) => { let v = p; v },
    }
}
fn main() -> unit {
    let b = observe(Signal::Reading(u8(23)));
    assert(b == u8(23));
    let d = observe(Signal::Idle);
    assert(d == u8(9));
    unit
}
