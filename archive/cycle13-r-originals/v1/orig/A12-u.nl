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
fn main() -> unit {
    let a = Array<u8,6>{u8(0), u8(4), u8(5), u8(3), u8(8), u8(255)};
    let h = Array<u32,4>{u32(0), u32(0), u32(0), u32(0)};
    loan_read(a) { |r| loan_write(h) { |w| tally(array_span(r), w) } };
    let h0 = loan_read(h) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(h0 == u32(3));
    let h1 = loan_read(h) { |r| let s = array_span(r); read(element(s, usize(1))) };
    assert(h1 == u32(1));
    let h2 = loan_read(h) { |r| let s = array_span(r); read(element(s, usize(2))) };
    assert(h2 == u32(0));
    let h3 = loan_read(h) { |r| let s = array_span(r); read(element(s, usize(3))) };
    assert(h3 == u32(2));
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
