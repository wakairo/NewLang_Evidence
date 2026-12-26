unchecked extern(c) fn c_read(fd: i32, to: span<write,u8>) -> i64;
unchecked extern(c) fn c_write(fd: i32, from: span<read,u8>) -> i64;
extern(c) type Log;
unchecked extern(c) fn log_put(l: ref<write,Log>, t: span<read,u8>) -> i32;
export(c) fn read_msg(fd: i32, nonnull out: span<write,u8>) -> i64 {
    let head = Array<u8,2>{u8(0), u8(0)};
    let n = loan_write(head) { |r| c_read(fd, array_span(r)) };
    if (n != i64(2)) { return i64(-1); } else { unit };
    let hi = loan_read(head) { |r| usize(read(element(array_span(r), usize(0)))) };
    let lo = loan_read(head) { |r| usize(read(element(array_span(r), usize(1)))) };
    let size = hi * usize(256) + lo;
    if (size > len(out)) { return i64(-2); } else { unit };
    c_read(fd, subspan(out, usize(0), size))
}
