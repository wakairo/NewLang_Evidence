fn insert_sorted(a: span<write,i32>, used: usize, x: i32) -> usize {
    let cap = len(a);
    if (used < cap) {
        let pos = loop (j = used) {
            if (j > usize(0)) {
                let p = j - usize(1);
                assert(p < cap && j < cap);
                let v = read(element(a, p));
                if (v > x) {
                    store(element(a, j), v);
                    continue(p);
                } else {
                    break j;
                }
            } else {
                break j;
            }
        };
        assert(pos < cap);
        store(element(a, pos), x);
        used + usize(1)
    } else {
        used
    }
}
fn main() -> unit {
    let a = Array<i32,5>{i32(-3), i32(4), i32(9), i32(0), i32(0)};
    let n = loan_write(a) { |w| insert_sorted(array_span(w), usize(3), i32(5)) };
    assert(n == usize(4));
    let m = loan_write(a) { |w| insert_sorted(array_span(w), n, i32(-7)) };
    assert(m == usize(5));
    let k = loan_write(a) { |w| insert_sorted(array_span(w), m, i32(1)) };
    assert(k == usize(5));
    let a0 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(a0 == i32(-7));
    let a1 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(1))) };
    assert(a1 == i32(-3));
    let a2 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(2))) };
    assert(a2 == i32(4));
    let a3 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(3))) };
    assert(a3 == i32(5));
    let a4 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(4))) };
    assert(a4 == i32(9));
    unit
}
