unchecked extern(c) fn c_read(fd: i32, to: span<write,u8>) -> i64;
unchecked extern(c) fn c_write(fd: i32, from: span<read,u8>) -> i64;
extern(c) type Log;
unchecked extern(c) fn log_put(l: ref<write,Log>, t: span<read,u8>) -> i32;
export(c) fn log_escaped(nonnull l: ref<write,Log>, nonnull s: span<read,u8>) -> i32 {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let c = read(element(s, i));
            let one = Array<u8,2>{u8(92), c};
            let r = loan_read(one) { |q| let t = array_span(q); if (c == u8(10)) { log_put(l, t) } else { log_put(l, subspan(t, usize(1), usize(1))) } };
            if (r < i32(0)) { break r; } else { unit };
            continue(i + usize(1));
        } else { break i32(0); }
    }
}
