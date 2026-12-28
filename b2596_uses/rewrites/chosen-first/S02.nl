fn first_difference(a: span<read,u8>, b: span<read,u8>, n: usize) -> usize {
    loop (i = usize(0)) {
        if (i < n && i < len(a) && i < len(b)) {
            if (lower(read(element(a, i))) == lower(read(element(b, i)))) { continue(i + usize(1)); } else { return i; }
        } else { return n; }
    }
}
fn compare_folded(a: span<read,u8>, b: span<read,u8>) -> i32 {
    let shorter = if (len(a) < len(b)) { len(a) } else { len(b) };
    let at = first_difference(a, b, shorter);
    let x = if (at < len(a)) { i32(lower(read(element(a, at)))) } else { i32(-1) };
    let y = if (at < len(b)) { i32(lower(read(element(b, at)))) } else { i32(-1) };
    if (x == y) { return i32(0); } else { };
    if (x < y) { i32(-1) } else { i32(1) }
}
