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
fn relay_call(s: span<read,i32>, out: ref<write,i32>) -> bool {
    max_sample(s, out)
}
fn main() -> unit {
    let a = Array<i32,5>{i32(-5), i32(3), i32(-2147483648), i32(3), i32(2)};
    let best = i32(-1);
    let ok = loan_read(a) { |r| loan_write(best) { |w| relay_call(array_span(r), w) } };
    assert(ok);
    let v = loan_read(best) { |r| read(r) };
    assert(v == i32(3));
    unit
}
