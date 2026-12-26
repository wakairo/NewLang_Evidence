fn index_of(s: span<read,u8>, x: u8) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) {
                return Option<usize>::Some(i);
            } else {
                continue(i + usize(1));
            }
        } else {
            return Option<usize>::None;
        }
    }
}
fn main() -> unit {
    let a = Array<u8,4>{u8(4), u8(5), u8(7), u8(7)};
    let h = loan_read(a) { |r| let s = array_span(r); index_of(s, u8(7)) };
    let h_at = match h {
        None => { usize(99) },
        Some(k) => { k },
    };
    assert(h_at == usize(2));
    let m = loan_read(a) { |r| let s = array_span(r); index_of(s, u8(8)) };
    let m_at = match m {
        None => { usize(99) },
        Some(k) => { k },
    };
    assert(m_at == usize(99));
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
