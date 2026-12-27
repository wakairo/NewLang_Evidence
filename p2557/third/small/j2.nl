fn put(s: span<write,u8>, k: usize, m: usize, x: u8) -> u8 {
    if (k >= len(s) || m >= len(s)) { return u8(0); } else { unit };
    store(element(s, k), x);
    if (k == m) { read(element(s, m)) } else { u8(1) }
}
fn main() -> unit {
    let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};
    let r = loan_write(a) { |w| put(array_span(w), usize(1), usize(2), u8(9)) };
    assert(r == u8(1));
}
