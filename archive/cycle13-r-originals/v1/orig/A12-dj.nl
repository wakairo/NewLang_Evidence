fn tally(s: span<read,u8>, hist: ref<write,Array<u32,4>>) -> unit {
    let h = array_span(hist);
    loop (i = usize(0)) {
        if (i < len(s)) {
            let k = usize(read(element(s, i)) % u8(4));
            if (k < len(h)) {
                let c = read(element(h, k));
                if (c < u32(4294967295)) {
                    store(element(h, k), c + u32(1));
                } else {
                };
                continue(i + usize(1));
            } else {
                break unit;
            }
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
