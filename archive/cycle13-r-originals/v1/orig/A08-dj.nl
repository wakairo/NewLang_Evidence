fn drain_total(b: HeapArray<u16>) -> m32 {
    let total = loan_read(b) { |r|
        let s = array_span(r);
        loop (i = usize(0), acc = m32(0)) {
            if (i < len(s)) {
                let x = read(element(s, i));
                continue(i + usize(1), acc + m32(x));
            } else {
                break acc;
            }
        }
    };
    release_heap(b);
    total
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
