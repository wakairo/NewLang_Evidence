// Three check sums over the same bytes: Adler-32, FNV-1a without the xor (FNV-0 with an
// addition), and the CRC-16 of the polynomial 0x8005, bit by bit without a table.
fn adler32(s: span<read,u8>) -> u32 {
    loop (i = usize(0), a = u32(1), b = u32(0)) {
        if (i >= len(s)) {
            // Both are below 65521.
            assert(a < u32(65521) && b < u32(65521));
            return { b * u32(65536) } + a;
        } else { unit };
        assert(a < u32(65521) && b < u32(65521));
        let x = { a + u32(read(element(s, i))) } % u32(65521);
        continue(i + usize(1), x, { b + x } % u32(65521));
    }
}

fn mixed(s: span<read,u8>) -> m64 {
    loop (i = usize(0), h = m64(14695981039346656037)) {
        if (i < len(s)) {
            let c = m64(usize(read(element(s, i))));
            continue(i + usize(1), { h + c } * m64(1099511628211));
        } else { return h; }
    }
}

// One bit at a time; the register moves to the left. A sum of bits modulo 2 stands for xor.
fn flip(a: u16, b: u16) -> u16 {
    loop (k = usize(0), a = a, b = b, unit_bit = u32(1), r = u32(0)) {
        if (k == usize(16)) {
            assert(r <= u32(65535));
            return u16(r);
        } else { unit };
        assert(unit_bit <= u32(32768) && r <= u32(65535));
        let differs = { a % u16(2) } != { b % u16(2) };
        let r2 = if (differs) { r + unit_bit } else { r };
        continue(k + usize(1), a / u16(2), b / u16(2), unit_bit * u32(2), r2);
    }
}

fn same(a: bool, b: bool) -> bool { if (a) { b } else { if (b) { false } else { true } } }

fn crc_bit(crc: u16, bit: bool) -> u16 {
    let high = crc >= u16(32768);
    let moved = crc << usize(1);
    if (same(high, bit)) { moved } else { flip(moved, u16(32773)) }
}

fn crc16(s: span<read,u8>) -> u16 {
    loop (i = usize(0), crc = u16(0)) {
        if (i >= len(s)) { return crc; } else { unit };
        let next = loop (k = usize(0), rest = read(element(s, i)), crc = crc) {
            if (k == usize(8)) { break crc; } else { unit };
            continue(k + usize(1), rest << usize(1), crc_bit(crc, rest >= u8(128)));
        };
        continue(i + usize(1), next);
    }
}

export(c) fn check_sums(nonnull s: span<read,u8>, nonnull adler: ref<write,u32>, nonnull mix: ref<write,m64>) -> u16 {
    store(adler, adler32(s));
    store(mix, mixed(s));
    crc16(s)
}
