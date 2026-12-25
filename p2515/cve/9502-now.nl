fn strip(dst: ref<write,Array<u8,8>>, src: ref<read,Array<u8,16>>, n: usize, off: usize) -> bool {
    if (n > usize(16)) { return false; } else { unit };
    if (off > n) { return false; } else { unit };
    let left = n - off;
    if (left > usize(8)) { return false; } else { unit };
    let d = array_span(dst);
    let s = array_span(src);
    loop (i = usize(0), from = off) {
        if (i < left) {
            if (from >= n) { return false; } else { unit };
            store(element(d, i), read(element(s, from)));
            continue(i + usize(1), from + usize(1));
        } else { return true; }
    }
}
fn main() -> unit {
    let d = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)};
    let s = Array<u8,16>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8), u8(9), u8(10), u8(11), u8(12), u8(13), u8(14), u8(15), u8(16)};
    let r = loan_write(d) { |w| loan_read(s) { |q| strip(w, q, usize(10), usize(3)) } };
    assert(r);
    let got = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(got == u8(10));
    unit
}
