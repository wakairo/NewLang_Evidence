fn matches(text: span<read,u8>, pattern: span<read,u8>) -> bool {
    loop (t = usize(0), p = usize(0), starred = false, after = usize(0), mark = usize(0)) {
        let p_ok = p < len(pattern);
        if (t >= len(text)) {
            let clean = loop (q = p) {
                if (q >= len(pattern)) { break true; } else { };
                if (read(element(pattern, q)) == u8(42)) { continue(q + usize(1)); } else { break false; }
            };
            return clean;
        } else { };
        let b = read(element(text, t));
        let c = if (p < len(pattern)) { read(element(pattern, p)) } else { u8(0) };
        if (p < len(pattern) && c == u8(42)) { continue(t, p + usize(1), true, p + usize(1), t); } else { };
        if (p < len(pattern)) {
            if (c == u8(63) || c == b) { continue(t + usize(1), p + usize(1), starred, after, mark); } else { };
        } else { };
        if (!starred || mark >= len(text)) { return false; } else { };
        continue(mark + usize(1), after, true, after, mark + usize(1));
    }
}
