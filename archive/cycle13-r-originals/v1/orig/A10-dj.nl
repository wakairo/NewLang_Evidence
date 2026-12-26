fn rotate_left_one(s: span<write,u32>) -> unit {
    let n = len(s);
    if (usize(0) < n) {
        let first = read(element(s, usize(0)));
        let last = loop (prev = usize(0), i = usize(1)) {
            if (i < n && prev < n) {
                let v = read(element(s, i));
                store(element(s, prev), v);
                continue(i, i + usize(1));
            } else {
                break prev;
            }
        };
        if (last < n) {
            store(element(s, last), first);
        } else {
        };
        unit
    } else {
        unit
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
