fn byte_sum(s: span<read,u8>) -> m32 {
    loop (i = usize(0), acc = m32(0)) {
        if (i < len(s)) {
            let x = read(element(s, i));
            continue(i + usize(1), acc + m32(x));
        } else {
            break acc;
        }
    }
}
fn relay_call(s: span<read,u8>) -> m32 {
    byte_sum(s)
}
fn main() -> unit {
    let a = Array<u8,6>{u8(250), u8(251), u8(252), u8(1), u8(0), u8(9)};
    let x = loan_read(a) { |r| let s = array_span(r); relay_call(s) };
    assert(x == m32(763));
    unit
}
