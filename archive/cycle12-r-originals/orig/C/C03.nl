export(c) fn parse_u32(cstr text: Option<span<read,u8>>, nonnull value: ref<write,u32>) -> u8 {
    match text {
        None => { u8(1) },
        Some(s) => {
            if (len(s) == usize(0)) { return u8(2); } else { };
            loop (i = usize(0), acc = u32(0)) {
                if (i < len(s)) { } else {
                    store(value, acc);
                    return u8(0);
                };
                let c = read(element(s, i));
                if (c < u8(48)) { return u8(2); } else { };
                if (c > u8(57)) { return u8(2); } else { };
                let digit = c - u8(48);
                if (acc > u32(429496729)) { return u8(3); } else { };
                let shifted = acc * u32(10);
                if (acc == u32(429496729)) {
                    if (digit > u8(5)) { return u8(3); } else { };
                    continue(i + usize(1), u32(4294967290) + u32(digit));
                } else {
                    if (shifted > u32(4294967280)) { return u8(3); } else { };
                    continue(i + usize(1), shifted + u32(digit));
                }
            }
        },
    }
}
