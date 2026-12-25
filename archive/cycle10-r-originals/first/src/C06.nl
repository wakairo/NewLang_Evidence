struct Segment { base: m64, count: m64 }
fn iov_length(v: span<read,Segment>) -> m64 {
    loop (i = usize(0), acc = m64(0)) {
        if (i < len(v)) {
            let e = element(v, i);
            let g = read(e);
            let c = g@count;
            continue(i + usize(1), acc + c);
        } else {
            break acc;
        }
    }
}
fn main() -> unit {
    let v = Array<Segment,3>{Segment { base: m64(4096), count: m64(10) }, Segment { base: m64(0), count: m64(0) }, Segment { base: m64(8192), count: m64(32) }};
    let u = Array<Segment,2>{Segment { base: m64(1), count: m64(18446744073709551615) }, Segment { base: m64(2), count: m64(3) }};
    let all = loan_read(v) { |r|
        let s = array_span(r);
        iov_length(s)
    };
    let none = loan_read(v) { |r|
        let s = array_span(r);
        let t = subspan(s, usize(0), usize(0));
        iov_length(t)
    };
    let wrap = loan_read(u) { |r|
        let s = array_span(r);
        iov_length(s)
    };
    assert(all == m64(42));
    assert(none == m64(0));
    assert(wrap == m64(2));
    unit
}
