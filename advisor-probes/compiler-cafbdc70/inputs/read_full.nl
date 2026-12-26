unchecked extern(c) fn c_read(fd: i32, to: span<write,u8>) -> i64;
unchecked extern(c) fn c_write(fd: i32, from: span<read,u8>) -> i64;
extern(c) type Log;
unchecked extern(c) fn log_put(l: ref<write,Log>, t: span<read,u8>) -> i32;
export(c) fn read_full(fd: i32, nonnull s: span<write,u8>) -> usize {
    loop (p = usize(0)) {
        if (p < len(s)) {
            let left = len(s) - p;
            let n = c_read(fd, subspan(s, p, left));
            if (n <= i64(0)) { break p; } else { unit };
            let k = usize(n);
            if (k > left) { break p; } else { unit };
            continue(p + k);
        } else { break p; }
    }
}
