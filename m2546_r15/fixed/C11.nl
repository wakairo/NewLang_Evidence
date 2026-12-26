fn put_be(out: span<write,u8>, v: u32) -> bool {
    if (len(out) == usize(4)) {
        let a = v >> usize(24);
        let b = v >> usize(16);
        let c = v >> usize(8);
        store(element(out, usize(0)), u8(a % u32(256)));
        store(element(out, usize(1)), u8(b % u32(256)));
        store(element(out, usize(2)), u8(c % u32(256)));
        store(element(out, usize(3)), u8(v % u32(256)));
        true
    } else { false }
}
fn get_be(s: span<read,u8>) -> Option<u32> {
    if (len(s) == usize(4)) {
        let a = u32(read(element(s, usize(0)))) * u32(16777216);
        let b = u32(read(element(s, usize(1)))) * u32(65536);
        let c = u32(read(element(s, usize(2)))) * u32(256);
        let d = u32(read(element(s, usize(3))));
        let low = b + c;
        let low2 = low + d;
        if (a <= u32(4278190080)) { Option<u32>::Some(a + low2) } else { Option<u32>::None }
    } else { Option<u32>::None }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    let v = u32(x) * u32(16843009);
    let buf = Array<u8,6>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(77)};
    let ok = loan_write(buf) { |w| put_be(subspan(array_span(w), usize(1), usize(4)), v) };
    let got = loan_read(buf) { |r| get_be(subspan(array_span(r), usize(1), usize(4))) };
    let edge = loan_read(buf) { |r| read(element(array_span(r), usize(5))) };
    match got {
        None => { usize(1) },
        Some(back) => {
            if (ok && back == v && edge == u8(77)) { usize(back) } else { usize(2) }
        },
    }
}
