export(c) fn adler32(nonnull data: span<read,u8>) -> u32 {
    loop (i = usize(0), a = u32(1), b = u32(0)) {
        if (i < len(data)) {
            let x = u32(read(element(data, i)));
            let a_sum = a + x;
            let a_next = a_sum % u32(65521);
            let b_sum = b + a_next;
            continue(i + usize(1), a_next, b_sum % u32(65521));
        } else {
            let high = b * u32(65536);
            return high + a;
        }
    }
}
