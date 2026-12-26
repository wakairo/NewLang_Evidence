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
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let s = Array<u8,16>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let r = loan_write(d) { |w| loan_read(s) { |q| strip(w, q, usize(10), usize(3)) } };
    assert(r);
    unit
}
