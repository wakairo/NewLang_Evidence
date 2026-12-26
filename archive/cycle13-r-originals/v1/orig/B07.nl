fn adler32(s: span<read,u8>) -> u32 {
    loop (i = usize(0), a = u32(1), b = u32(0)) {
        assert(a < u32(65521) && b < u32(65521));
        if (i < len(s)) {
            let x = read(element(s, i));
            let sum = a + u32(x);
            let a2 = sum % u32(65521);
            let sum2 = b + a2;
            continue(i + usize(1), a2, sum2 % u32(65521));
        } else {
            let high = b * u32(65536);
            break high + a;
        }
    }
}
fn main() -> unit {
    let s0 = Array<u8,9>{u8(87), u8(105), u8(107), u8(105), u8(112), u8(101), u8(100), u8(105), u8(97)};
    let h0 = loan_read(s0) { |r| adler32(array_span(r)) };
    assert(h0 == u32(300286872));
    let s1 = Array<u8,0>{};
    let h1 = loan_read(s1) { |r| adler32(array_span(r)) };
    assert(h1 == u32(1));
    let s2 = Array<u8,1>{u8(97)};
    let h2 = loan_read(s2) { |r| adler32(array_span(r)) };
    assert(h2 == u32(6422626));
    unit
}
