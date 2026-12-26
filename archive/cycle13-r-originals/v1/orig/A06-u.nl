struct Stats { count: u32, peak: u32 }

fn record(st: ref<write,Stats>, v: u32) -> unit {
    let c = read(st@count);
    if (c < u32(4294967295)) {
        store(st@count, c + u32(1));
    } else {
    };
    let p = read(st@peak);
    if (p < v) {
        store(st@peak, v);
    } else {
    };
    unit
}
fn main() -> unit {
    let t = Stats { count: u32(0), peak: u32(0) };
    loan_write(t) { |w| record(w, u32(5)) };
    loan_write(t) { |w| record(w, u32(9)) };
    loan_write(t) { |w| record(w, u32(3)) };
    let c = t@count;
    let p = t@peak;
    assert(c == u32(3));
    assert(p == u32(9));
    unit
}
struct Unrelated { flag: bool, width: u16 }

sum UnrelatedState { Idle, Busy(u8), }

fn unrelated_twice(x: u16) -> m16 {
    m16(x) + m16(x)
}

fn unrelated_level(s: UnrelatedState) -> u8 {
    match s {
        Idle => { u8(0) },
        Busy(n) => { n },
    }
}

fn unrelated_width(u: Unrelated) -> u16 {
    if (u@flag) { u@width } else { u16(0) }
}
