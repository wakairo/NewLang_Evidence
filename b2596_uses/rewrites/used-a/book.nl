fn least(a: usize, b: usize) -> usize {
    if (b <= a) { return b; } else { unit };
    a
}
fn least_u64(a: u64, b: u64) -> u64 {
    if (b <= a) { return b; } else { unit };
    a
}
fn days_in_month(y: u64, m: u64) -> u64 {
    if (m == u64(0) || m > u64(12)) { return u64(31); } else { unit };
    if (m == u64(2)) { return if (is_leap(y)) { u64(29) } else { u64(28) }; } else { unit };
    let odd = { m + m / u64(8) } % u64(2);
    u64(30) + odd
}
fn remember(b: ref<write,Book>, c: Change) -> unit {
    let n = read(b@changed);
    let full = n >= len(array_span(b@changes));
    if (full) { store(b@changed, drop_half(array_span(b@changes))) } else { unit };
    let at = read(b@changed);
    let list = array_span(b@changes);
    if (at >= len(list)) { if (full) { store(b@changed, n) } else { unit }; return unit; } else { unit };
    store(b@changed, at + usize(1));
    store(element(list, at), c)
}
