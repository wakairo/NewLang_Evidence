fn byte_total(s: span<read,u8>) -> u16 {
    loop (i = usize(0), sum = u16(0)) {
        if (i < len(s)) {
            let x = read(element(s, i));
            let next = u32(sum) + u32(x);
            if (next <= u32(65535)) {
                continue(i + usize(1), u16(next));
            } else {
                return u16(65535);
            }
        } else {
            break sum;
        }
    }
}
fn main() -> unit {
    let a = Array<u8,3>{u8(200), u8(100), u8(255)};
    let x = loan_read(a) { |r| byte_total(array_span(r)) };
    assert(x == u16(555));
    unit
}
