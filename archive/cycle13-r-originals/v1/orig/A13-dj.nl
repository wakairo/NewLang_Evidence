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
fn max_sample(s: span<read,i32>, out: ref<write,i32>) -> bool {
    let n = len(s);
    if (usize(0) < n) {
        let first = read(element(s, usize(0)));
        let best = loop (i = usize(1), m = first) {
            if (i < n) {
                let v = read(element(s, i));
                if (v > m) {
                    continue(i + usize(1), v);
                } else {
                    continue(i + usize(1), m);
                }
            } else {
                break m;
            }
        };
        store(out, best);
        true
    } else {
        false
    }
}
