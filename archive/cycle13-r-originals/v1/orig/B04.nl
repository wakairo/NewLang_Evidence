fn lower_bound(a: span<read,u32>, x: u32) -> usize {
    let n = len(a);
    loop (lo = usize(0), hi = n) {
        if (lo < hi) {
            let gap = hi - lo;
            let half = gap / usize(2);
            let mid = lo + half;
            assert(mid < n);
            if (read(element(a, mid)) < x) {
                continue(mid + usize(1), hi);
            } else {
                continue(lo, mid);
            }
        } else {
            break lo;
        }
    }
}
fn main() -> unit {
    let t = Array<u32,5>{u32(2), u32(4), u32(4), u32(9), u32(12)};
    let p1 = loan_read(t) { |r| lower_bound(array_span(r), u32(1)) };
    assert(p1 == usize(0));
    let p4 = loan_read(t) { |r| lower_bound(array_span(r), u32(4)) };
    assert(p4 == usize(1));
    let p5 = loan_read(t) { |r| lower_bound(array_span(r), u32(5)) };
    assert(p5 == usize(3));
    let p12 = loan_read(t) { |r| lower_bound(array_span(r), u32(12)) };
    assert(p12 == usize(4));
    let p13 = loan_read(t) { |r| lower_bound(array_span(r), u32(13)) };
    assert(p13 == usize(5));
    let e = Array<u32,0>{};
    let q = loan_read(e) { |r| lower_bound(array_span(r), u32(3)) };
    assert(q == usize(0));
    unit
}
