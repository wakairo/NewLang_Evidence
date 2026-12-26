fn parse_u32(s: span<read,u8>, out: ref<write,u32>) -> bool {
    let n = len(s);
    if (n == usize(0)) {
        return false;
    } else {
    };
    loop (i = usize(0), acc = u32(0)) {
        if (i < n) {
            let c = read(element(s, i));
            if (c >= u8(48) && c <= u8(57)) {
                let digit = c - u8(48);
                let wide = u64(acc) * u64(10);
                let next = wide + u64(digit);
                if (next <= u64(4294967295)) {
                    continue(i + usize(1), u32(next));
                } else {
                    return false;
                }
            } else {
                return false;
            }
        } else {
            store(out, acc);
            return true;
        }
    }
}
fn main() -> unit {
    let s0 = Array<u8,10>{u8(52), u8(50), u8(57), u8(52), u8(57), u8(54), u8(55), u8(50), u8(57), u8(53)};
    let o0 = u32(77);
    let r0 = loan_read(s0) { |r| loan_write(o0) { |w| parse_u32(array_span(r), w) } };
    assert(r0);
    let v0 = loan_read(o0) { |r| read(r) };
    assert(v0 == u32(4294967295));
    let s1 = Array<u8,10>{u8(52), u8(50), u8(57), u8(52), u8(57), u8(54), u8(55), u8(50), u8(57), u8(54)};
    let o1 = u32(77);
    let r1 = loan_read(s1) { |r| loan_write(o1) { |w| parse_u32(array_span(r), w) } };
    let r1_n = if (r1) { u8(1) } else { u8(0) };
    assert(r1_n == u8(0));
    let v1 = loan_read(o1) { |r| read(r) };
    assert(v1 == u32(77));
    let s2 = Array<u8,0>{};
    let o2 = u32(77);
    let r2 = loan_read(s2) { |r| loan_write(o2) { |w| parse_u32(array_span(r), w) } };
    let r2_n = if (r2) { u8(1) } else { u8(0) };
    assert(r2_n == u8(0));
    let v2 = loan_read(o2) { |r| read(r) };
    assert(v2 == u32(77));
    let s3 = Array<u8,3>{u8(49), u8(50), u8(97)};
    let o3 = u32(77);
    let r3 = loan_read(s3) { |r| loan_write(o3) { |w| parse_u32(array_span(r), w) } };
    let r3_n = if (r3) { u8(1) } else { u8(0) };
    assert(r3_n == u8(0));
    let v3 = loan_read(o3) { |r| read(r) };
    assert(v3 == u32(77));
    let s4 = Array<u8,3>{u8(48), u8(48), u8(55)};
    let o4 = u32(77);
    let r4 = loan_read(s4) { |r| loan_write(o4) { |w| parse_u32(array_span(r), w) } };
    assert(r4);
    let v4 = loan_read(o4) { |r| read(r) };
    assert(v4 == u32(7));
    unit
}
