fn compare_bytes(a: span<read,u8>, b: span<read,u8>) -> i32 {
    let na = len(a);
    let nb = len(b);
    loop (i = usize(0)) {
        if (i < na && i < nb) {
            let x = read(element(a, i));
            let y = read(element(b, i));
            if (x < y) {
                return i32(-1);
            } else {
            };
            if (x > y) {
                return i32(1);
            } else {
            };
            continue(i + usize(1));
        } else {
            break unit;
        }
    };
    if (na < nb) {
        i32(-1)
    } else {
        if (na > nb) { i32(1) } else { i32(0) }
    }
}
fn main() -> unit {
    let x0 = Array<u8,3>{u8(97), u8(98), u8(99)};
    let y0 = Array<u8,3>{u8(97), u8(98), u8(100)};
    let c0 = loan_read(x0) { |p| loan_read(y0) { |q| compare_bytes(array_span(p), array_span(q)) } };
    assert(c0 == i32(-1));
    let x1 = Array<u8,3>{u8(97), u8(98), u8(99)};
    let y1 = Array<u8,2>{u8(97), u8(98)};
    let c1 = loan_read(x1) { |p| loan_read(y1) { |q| compare_bytes(array_span(p), array_span(q)) } };
    assert(c1 == i32(1));
    let x2 = Array<u8,0>{};
    let y2 = Array<u8,0>{};
    let c2 = loan_read(x2) { |p| loan_read(y2) { |q| compare_bytes(array_span(p), array_span(q)) } };
    assert(c2 == i32(0));
    let x3 = Array<u8,1>{u8(98)};
    let y3 = Array<u8,3>{u8(97), u8(98), u8(99)};
    let c3 = loan_read(x3) { |p| loan_read(y3) { |q| compare_bytes(array_span(p), array_span(q)) } };
    assert(c3 == i32(1));
    let x4 = Array<u8,0>{};
    let y4 = Array<u8,1>{u8(97)};
    let c4 = loan_read(x4) { |p| loan_read(y4) { |q| compare_bytes(array_span(p), array_span(q)) } };
    assert(c4 == i32(-1));
    unit
}
