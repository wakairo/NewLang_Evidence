fn digit_count(v: u32) -> usize {
    loop (k = usize(1), rest = v) {
        if (rest >= u32(10)) {
            assert(k < usize(10));
            continue(k + usize(1), rest / u32(10));
        } else {
            break k;
        }
    }
}

fn u32_to_dec(buf: span<write,u8>, v: u32) -> usize {
    let cap = len(buf);
    let width = digit_count(v);
    if (width <= cap) {
        loop (pos = width, rest = v) {
            if (pos > usize(0)) {
                let at = pos - usize(1);
                assert(at < cap);
                let digit = u8(rest % u32(10));
                store(element(buf, at), u8(48) + digit);
                continue(at, rest / u32(10));
            } else {
                break width;
            }
        }
    } else {
        usize(0)
    }
}
fn main() -> unit {
    let b0 = Array<u8,2>{u8(35), u8(35)};
    let n0 = loan_write(b0) { |w| u32_to_dec(array_span(w), u32(0)) };
    assert(n0 == usize(1));
    let b00 = loan_read(b0) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(b00 == u8(48));
    let b01 = loan_read(b0) { |r| let s = array_span(r); read(element(s, usize(1))) };
    assert(b01 == u8(35));
    let b1 = Array<u8,10>{u8(35), u8(35), u8(35), u8(35), u8(35), u8(35), u8(35), u8(35), u8(35), u8(35)};
    let n1 = loan_write(b1) { |w| u32_to_dec(array_span(w), u32(4294967295)) };
    assert(n1 == usize(10));
    let b10 = loan_read(b1) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(b10 == u8(52));
    let b11 = loan_read(b1) { |r| let s = array_span(r); read(element(s, usize(1))) };
    assert(b11 == u8(50));
    let b12 = loan_read(b1) { |r| let s = array_span(r); read(element(s, usize(2))) };
    assert(b12 == u8(57));
    let b13 = loan_read(b1) { |r| let s = array_span(r); read(element(s, usize(3))) };
    assert(b13 == u8(52));
    let b14 = loan_read(b1) { |r| let s = array_span(r); read(element(s, usize(4))) };
    assert(b14 == u8(57));
    let b15 = loan_read(b1) { |r| let s = array_span(r); read(element(s, usize(5))) };
    assert(b15 == u8(54));
    let b16 = loan_read(b1) { |r| let s = array_span(r); read(element(s, usize(6))) };
    assert(b16 == u8(55));
    let b17 = loan_read(b1) { |r| let s = array_span(r); read(element(s, usize(7))) };
    assert(b17 == u8(50));
    let b18 = loan_read(b1) { |r| let s = array_span(r); read(element(s, usize(8))) };
    assert(b18 == u8(57));
    let b19 = loan_read(b1) { |r| let s = array_span(r); read(element(s, usize(9))) };
    assert(b19 == u8(53));
    let b2 = Array<u8,2>{u8(35), u8(35)};
    let n2 = loan_write(b2) { |w| u32_to_dec(array_span(w), u32(100)) };
    assert(n2 == usize(0));
    let b20 = loan_read(b2) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(b20 == u8(35));
    let b21 = loan_read(b2) { |r| let s = array_span(r); read(element(s, usize(1))) };
    assert(b21 == u8(35));
    let b3 = Array<u8,4>{u8(35), u8(35), u8(35), u8(35)};
    let n3 = loan_write(b3) { |w| u32_to_dec(array_span(w), u32(905)) };
    assert(n3 == usize(3));
    let b30 = loan_read(b3) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(b30 == u8(57));
    let b31 = loan_read(b3) { |r| let s = array_span(r); read(element(s, usize(1))) };
    assert(b31 == u8(48));
    let b32 = loan_read(b3) { |r| let s = array_span(r); read(element(s, usize(2))) };
    assert(b32 == u8(53));
    let b33 = loan_read(b3) { |r| let s = array_span(r); read(element(s, usize(3))) };
    assert(b33 == u8(35));
    unit
}
