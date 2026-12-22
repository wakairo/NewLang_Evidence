fn count_big(input: ref<read,Array<u8,8>>) -> usize {
    let view = array_span(input);
    let n = loop (i = usize(0), c = usize(0)) {
        if (i < len(view)) {
            let x = read(element(view, i));
            if (x > u8(100)) { continue(i + usize(1), c + usize(1)); } else { continue(i + usize(1), c); }
        } else { break c; }
    };
    n
}
fn main() -> unit {
    let a = Array<u8,8>{u8(1),u8(200),u8(3),u8(150),u8(5),u8(6),u8(255),u8(8)};
    let n = loan_read(a) { |r| count_big(r) };
    assert(n == usize(3));
    unit
}
