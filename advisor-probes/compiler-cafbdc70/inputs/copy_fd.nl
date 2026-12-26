unchecked extern(c) fn c_read(fd: i32, to: span<write,u8>) -> i64;
unchecked extern(c) fn c_write(fd: i32, from: span<read,u8>) -> i64;
extern(c) type Log;
unchecked extern(c) fn log_put(l: ref<write,Log>, t: span<read,u8>) -> i32;
export(c) fn copy_fd(from: i32, to: i32) -> i32 {
    match try_heap_array<u8>(usize(4096)) { None => { i32(-1) }, Some(b) => {
        let r = loop (t = i32(0)) {
            if (t >= i32(100000)) { break i32(-3); } else { unit };
            let n = loan_write(b) { |r| c_read(from, array_span(r)) };
            if (n == i64(0)) { break i32(0); } else { unit };
            if (n < i64(0) || n > i64(4096)) { break i32(-2); } else { unit };
            let k = usize(n);
            let w = loan_read(b) { |r| c_write(to, subspan(array_span(r), usize(0), k)) };
            if (w != n) { break i32(-4); } else { unit };
            continue(t + i32(1));
        };
        release_heap(b);
        r
    }, }
}
