fn fill_bytes(s: span<write,u8>, x: u8) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            store(element(s, i), x);
            continue(i + usize(1));
        } else {
            break unit;
        }
    }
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
