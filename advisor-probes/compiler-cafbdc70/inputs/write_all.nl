unchecked extern(c) fn c_read(fd: i32, to: span<write,u8>) -> i64;
unchecked extern(c) fn c_write(fd: i32, from: span<read,u8>) -> i64;
extern(c) type Log;
unchecked extern(c) fn log_put(l: ref<write,Log>, t: span<read,u8>) -> i32;
export(c) fn write_all(fd: i32, nonnull s: span<read,u8>) -> i32 {
    loop (p = usize(0)) {
        if (p < len(s)) {
            let left = len(s) - p;
            let n = c_write(fd, subspan(s, p, left));
            if (n <= i64(0)) { break i32(-1); } else { unit };
            let k = usize(n);
            if (k > left) { break i32(-2); } else { unit };
            continue(p + k);
        } else { break i32(0); }
    }
}
