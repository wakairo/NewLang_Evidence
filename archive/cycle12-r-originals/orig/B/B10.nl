fn plain_count(s: span<read,u8>) -> u8 {
    loop (i = usize(0), last = u8(0)) {
        if (i == len(s)) { return last; } else { };
        let c = read(element(s, i));
        if (c == u8(92)) {
            continue(i + usize(2), c);
        } else { continue(i + usize(1), c); }
    }
}
