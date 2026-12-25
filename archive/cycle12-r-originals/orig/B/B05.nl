fn insert_sorted(s: span<write,i32>, used: usize, x: i32) -> bool {
    if (used < len(s)) {
        loop (gap = used) {
            if (gap == usize(0)) {
                store(element(s, gap), x);
                return true;
            } else { };
            let before = gap - usize(1);
            let v = read(element(s, before));
            if (v > x) {
                store(element(s, gap), v);
                continue(before);
            } else {
                store(element(s, gap), x);
                return true;
            }
        }
    } else { false }
}

fn main() -> unit {
    let none = Array<i32,0>{};
    let one = Array<i32,1>{i32(0)};
    let many = Array<i32,4>{i32(10), i32(20), i32(30), i32(0)};
    let a = loan_write(none) { |w| let s = array_span(w); insert_sorted(s, usize(0), i32(5)) };
    let b = loan_write(one) { |w| let s = array_span(w); insert_sorted(s, usize(0), i32(5)) };
    let c = loan_write(many) { |w| let s = array_span(w); insert_sorted(s, usize(3), i32(15)) };
    let d = loan_write(many) { |w| let s = array_span(w); insert_sorted(s, usize(4), i32(1)) };
    let one0 = loan_read(one) { |r| let s = array_span(r); read(element(s, usize(0))) };
    let m0 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(0))) };
    let m1 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(1))) };
    let m2 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(2))) };
    let m3 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(3))) };
    let e = loan_write(many) { |w| let s = array_span(w); insert_sorted(s, usize(2), i32(-1)) };
    let n0 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(0))) };
    let n1 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(1))) };
    let n2 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(2))) };
    let n3 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(3))) };
    let refused = if (a) { false } else { true };
    let full = if (d) { false } else { true };
    assert(refused);
    assert(b);
    assert(c);
    assert(full);
    assert(one0 == i32(5));
    assert(m0 == i32(10));
    assert(m1 == i32(15));
    assert(m2 == i32(20));
    assert(m3 == i32(30));
    assert(e);
    assert(n0 == i32(-1));
    assert(n1 == i32(10));
    assert(n2 == i32(15));
    assert(n3 == i32(30));
    unit
}
