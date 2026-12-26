fn put_byte(out: span<write,u8>, pending: ref<write,u64>, c: u8) -> unit {
    let at = read(pending);
    let n = len(out);
    let i = usize(at);
    assert(i <= n);
    store(element(out, i), c);
    store(pending, at + u64(1))
}
export(c) fn bi_flush_core(nonnull out: span<write,u8>, nonnull pending: ref<write,u64>, nonnull bi_buf: ref<write,u16>, nonnull bi_valid: ref<write,i32>) -> unit {
    let valid = read(bi_valid);
    let buf = read(bi_buf);
    if (valid == i32(16)) {
        put_byte(out, pending, u8(buf % u16(256)));
        put_byte(out, pending, u8(buf / u16(256)));
        store(bi_buf, u16(0));
        store(bi_valid, i32(0))
    } else {
        if (valid >= i32(8)) {
            put_byte(out, pending, u8(buf % u16(256)));
            store(bi_buf, buf / u16(256));
            store(bi_valid, valid - i32(8))
        } else { unit }
    }
}
