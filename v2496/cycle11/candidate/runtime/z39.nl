struct Deflate { bi_valid: i32, bi_buf: u16, pending: usize, pending_buf: HeapArray<u8> }

fn put_byte(s: ref<write,Deflate>, c: u8) -> unit {
    let out = array_span(s@pending_buf);
    let at = read(s@pending);
    let size = len(out);
    assert(at < size);
    store(element(out, at), c);
    store(s@pending, at + usize(1))
}

fn put_short(s: ref<write,Deflate>, w: u16) -> unit {
    put_byte(s, u8(w % u16(256)));
    put_byte(s, u8(w / u16(256)))
}

fn bi_flush(s: ref<write,Deflate>) -> unit {
    let valid = read(s@bi_valid);
    let buf = read(s@bi_buf);
    if (valid == i32(16)) {
        put_short(s, buf);
        store(s@bi_buf, u16(0));
        store(s@bi_valid, i32(0))
    } else {
        if (valid >= i32(8)) {
            put_byte(s, u8(buf % u16(256)));
            store(s@bi_buf, buf / u16(256));
            store(s@bi_valid, valid - i32(8))
        } else { unit }
    }
}

fn go(n: usize, at: usize, valid: i32, buf: u16, d: span<write,u8>) -> usize {
    match try_heap_array<u8>(n) {
        None => { usize(999999) },
        Some(o) => {
            let s = Deflate { bi_valid: valid, bi_buf: buf, pending: at, pending_buf: o };
            loan_write(s) { |p| bi_flush(p) };
            let Deflate { bi_valid, bi_buf, pending, pending_buf } = s;
            loan_read(pending_buf) { |p| copy_out(array_span(p), d) };
            release_heap(pending_buf);
            pending
        },
    }
}

fn copy_out(from: span<read,u8>, to: span<write,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(from)) {
            if (i < len(to)) {
                store(element(to, i), read(element(from, i)));
                continue(i + usize(1));
            } else { return unit; }
        } else { return unit; }
    }
}

fn main() -> unit {
    let d = Array<u8,2>{u8(0), u8(0)};
    let r = loan_write(d) { |q| go(usize(2), usize(0), i32(16), u16(7), array_span(q)) };
    unit
}
