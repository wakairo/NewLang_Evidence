unchecked extern(c) fn c_read(fd: i32, to: span<write,u8>) -> i64;
unchecked extern(c) fn c_write(fd: i32, from: span<read,u8>) -> i64;
extern(c) type Log;
unchecked extern(c) fn log_put(l: ref<write,Log>, t: span<read,u8>) -> i32;
fn fill(h: HeapArray<u8>, fd: i32) -> Option<HeapArray<u8>> {
    let r = loop (i = i32(0)) {
        if (i < i32(3)) {
            let n = loan_write(h) { |r| c_read(fd, array_span(r)) };
            if (n > i64(0)) { return Option<HeapArray<u8>>::Some(h); } else { unit };
            continue(i + i32(1));
        } else { break unit; }
    };
    release_heap(h);
    Option<HeapArray<u8>>::None
}
