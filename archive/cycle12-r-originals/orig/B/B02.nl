fn largest(s: span<read,i32>, missing: i32) -> i32 {
    if (len(s) == usize(0)) { return missing; } else { };
    let best = loop (i = usize(1), top = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) > read(element(s, top))) {
                continue(i + usize(1), i);
            } else { continue(i + usize(1), top); }
        } else { break top; }
    };
    read(element(s, best))
}

fn main() -> unit {
    let none = Array<i32,0>{};
    let one = Array<i32,1>{i32(-5)};
    let many = Array<i32,5>{i32(-9), i32(4), i32(12), i32(12), i32(-1)};
    let first = Array<i32,3>{i32(6), i32(5), i32(-6)};
    let a = loan_read(none) { |r| let s = array_span(r); largest(s, i32(-77)) };
    let b = loan_read(one) { |r| let s = array_span(r); largest(s, i32(-77)) };
    let c = loan_read(many) { |r| let s = array_span(r); largest(s, i32(-77)) };
    let d = loan_read(first) { |r| let s = array_span(r); largest(s, i32(-77)) };
    assert(a == i32(-77));
    assert(b == i32(-5));
    assert(c == i32(12));
    assert(d == i32(6));
    unit
}
