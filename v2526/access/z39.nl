extern(c) type deflate_state;
unchecked extern(c) fn ds_bi_valid(s: ref<read,deflate_state>) -> i32;
unchecked extern(c) fn ds_set_bi_valid(s: ref<write,deflate_state>, v: i32) -> unit;
unchecked extern(c) fn ds_bi_buf(s: ref<read,deflate_state>) -> u16;
unchecked extern(c) fn ds_set_bi_buf(s: ref<write,deflate_state>, v: u16) -> unit;
unchecked extern(c) fn ds_put_byte(s: ref<write,deflate_state>, c: u8) -> unit;

export(c) fn bi_flush(nonnull s: ref<write,deflate_state>) -> unit {
    let valid = ds_bi_valid(s);
    let buf = ds_bi_buf(s);
    if (valid == i32(16)) {
        ds_put_byte(s, u8(buf % u16(256)));
        ds_put_byte(s, u8(buf / u16(256)));
        ds_set_bi_buf(s, u16(0));
        ds_set_bi_valid(s, i32(0))
    } else {
        if (valid >= i32(8)) {
            ds_put_byte(s, u8(buf % u16(256)));
            ds_set_bi_buf(s, buf / u16(256));
            ds_set_bi_valid(s, valid - i32(8))
        } else { unit }
    }
}
