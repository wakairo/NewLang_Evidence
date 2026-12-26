fn reverse_bytes(s: span<write,u8>) -> unit {
    let n = len(s);
    loop (lo = usize(0), hi = n) {
        if (lo < hi) {
            let last = hi - usize(1);
            if (lo < n && last < n) {
                swap(element(s, lo), element(s, last));
                continue(lo + usize(1), last);
            } else {
                break unit;
            }
        } else {
            break unit;
        }
    }
}
fn relay_call(s: span<write,u8>) -> unit {
    reverse_bytes(s)
}
