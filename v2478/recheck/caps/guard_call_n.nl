fn copy(dst: ref<write,Array<u8,8>>, n: usize) -> bool {
    if (n <= usize(8)) {
        let d = array_span(dst);
        loop (i = usize(0)) {
            if (i < n) { store(element(d, i), u8(7)); continue(i + usize(1)); } else { break true; }
        }
    } else { false }
}
fn main() -> unit {
    let b = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let ok = loan_write(b) { |d| copy(d, usize(5)) };
    assert(ok);
    unit
}
