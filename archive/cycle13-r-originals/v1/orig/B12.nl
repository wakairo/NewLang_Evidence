fn mix_clip(dst: span<write,i16>, src: span<read,i16>) -> usize {
    let n = len(dst);
    let m = len(src);
    loop (i = usize(0), clipped = usize(0)) {
        if (i < n && i < m) {
            let sum = i32(read(element(dst, i))) + i32(read(element(src, i)));
            if (sum > i32(32767)) {
                store(element(dst, i), i16(32767));
                assert(clipped < n);
                continue(i + usize(1), clipped + usize(1));
            } else {
                if (sum < i32(-32768)) {
                    store(element(dst, i), i16(-32768));
                    assert(clipped < n);
                    continue(i + usize(1), clipped + usize(1));
                } else {
                    store(element(dst, i), i16(sum));
                    continue(i + usize(1), clipped);
                }
            }
        } else {
            break clipped;
        }
    }
}
fn main() -> unit {
    let a = Array<i16,5>{i16(30000), i16(-30000), i16(5), i16(32767), i16(1)};
    let z = Array<i16,4>{i16(10000), i16(-2769), i16(-9), i16(0)};
    let c = loan_write(a) { |w| loan_read(z) { |r| mix_clip(array_span(w), array_span(r)) } };
    assert(c == usize(2));
    let a0 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(a0 == i16(32767));
    let a1 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(1))) };
    assert(a1 == i16(-32768));
    let a2 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(2))) };
    assert(a2 == i16(-4));
    let a3 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(3))) };
    assert(a3 == i16(32767));
    let a4 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(4))) };
    assert(a4 == i16(1));
    unit
}
