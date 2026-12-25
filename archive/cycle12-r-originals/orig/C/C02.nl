fn hex_digit(v: u8) -> u8 {
    if (v < u8(10)) { v + u8(48) } else {
        if (v < u8(16)) { v + u8(87) } else { u8(63) }
    }
}

export(c) fn hex_encode(nonnull data: span<read,u8>, nonnull text: span<write,u8>, nonnull written: ref<write,usize>) -> bool {
    store(written, usize(0));
    let pairs = len(text) / usize(2);
    if (pairs < len(data)) { return false; } else { };
    loop (i = usize(0), at = usize(0)) {
        if (i < len(data)) {
            let v = read(element(data, i));
            if (at < len(text)) { } else { return false; };
            store(element(text, at), hex_digit(v / u8(16)));
            let second = at + usize(1);
            if (second < len(text)) { } else { return false; };
            store(element(text, second), hex_digit(v % u8(16)));
            continue(i + usize(1), second + usize(1));
        } else {
            store(written, at);
            return true;
        }
    }
}
