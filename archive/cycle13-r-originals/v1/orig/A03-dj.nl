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
fn reverse_bytes(s: span<write,u8>) -> unit {
    let n = len(s);
    loop (lo = usize(0), hi = n) {
        if (lo < hi) {
            let last = hi - usize(1);
            if (lo < n && last < n) {
                swap(element(s, lo), element(s, last));
                continue(lo + usize(1), last);
            } else {
                break unit;
            }
        } else {
            break unit;
        }
    }
}
