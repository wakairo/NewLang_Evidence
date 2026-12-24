fn adler32_z(adler: u32, buf: ref<read,Array<u8,16>>, len: usize) -> u32 {
    if (len > usize(16)) { return adler; } else { unit };
    let s = array_span(buf);
    loop (i = usize(0), a = adler % u32(65536), b = adler / u32(65536)) {
        if (i < len) {
            let x = u32(read(element(s, i)));
            let a1 = a % u32(65521);
            let b1 = b % u32(65521);
            let a2 = a1 + x;
            let b2 = b1 + a2;
            continue(i + usize(1), a2, b2);
        } else {
            let lo = a % u32(65521);
            let hi = b % u32(65521);
            let up = hi * u32(65536);
            return up + lo;
        }
    }
}

fn adler32(adler: u32, buf: ref<read,Array<u8,16>>, len: usize) -> u32 {
    adler32_z(adler, buf, len)
}

fn main() -> unit {
    let t = Array<u8,16>{u8(97), u8(98), u8(99), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let x = loan_read(t) { |p| adler32(u32(1), p, usize(3)) };
    assert(x == u32(38600999));
    unit
}
