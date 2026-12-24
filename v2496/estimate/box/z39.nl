struct State { bi_valid: u32, bi_buf: u16, pending: usize }

fn put_byte(s: ref<write,State>, out: ref<write,Array<u8,16>>, c: u8) -> unit {
    let at = read(s@pending);
    if (at < usize(16)) {
        store(element(array_span(out), at), c);
        store(s@pending, at + usize(1))
    } else { unit }
}

fn bi_flush(s: ref<write,State>, out: ref<write,Array<u8,16>>) -> unit {
    let valid = read(s@bi_valid);
    let buf = read(s@bi_buf);
    let low = u8(buf % u16(256));
    let high = u8(buf / u16(256));
    if (valid == u32(16)) {
        put_byte(s, out, low);
        put_byte(s, out, high);
        store(s@bi_buf, u16(0));
        store(s@bi_valid, u32(0))
    } else {
        if (valid >= u32(8)) {
            put_byte(s, out, low);
            store(s@bi_buf, buf / u16(256));
            store(s@bi_valid, valid - u32(8))
        } else { unit }
    }
}

fn main() -> unit {
    let d = Array<u8,16>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let st = State { bi_valid: u32(10), bi_buf: u16(513), pending: usize(0) };
    loan_write(st) { |s| loan_write(d) { |q| bi_flush(s, q) } };
    let first = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(first == u8(1));
    let left = loan_read(st) { |s| read(s@bi_valid) };
    assert(left == u32(2));
    unit
}
