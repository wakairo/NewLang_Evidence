fn plain_count(s: span<read,u8>) -> u8 {
    loop (i = usize(0), last = u8(0)) {
        if (i < len(s)) { } else { return last; };
        let c = read(element(s, i));
        if (c == u8(92)) {
            let next = i + usize(1);
            if (next < len(s)) { continue(next + usize(1), c); } else { return c; }
        } else { continue(i + usize(1), c); }
    }
}
