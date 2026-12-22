sum Signal { Idle, Reading(u8) }
fn observe(r: ref<read,Signal>) -> u8 {
    match r {
        Idle => { return u8(9); },
        Reading(p) => { let v = read(p); return v; },
    }
}
fn main() -> unit {
    let a = Signal::Reading(u8(23));
    let b = loan_read(a) { |r| observe(r) };
    assert(b == u8(23));
    let c = Signal::Idle;
    let d = loan_read(c) { |r| observe(r) };
    assert(d == u8(9));
    unit
}
