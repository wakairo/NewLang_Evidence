fn count_lines(s: span<read,u8>) -> m64 {
    loop (i = usize(0), lines = m64(0), open = false) {
        if (i < len(s)) {
            let c = read(element(s, i));
            if (c == u8(10)) {
                continue(i + usize(1), lines + m64(1), false);
            } else {
                continue(i + usize(1), lines);
            }
        } else {
            if (open) {
                break lines + m64(1);
            } else {
                break lines;
            }
        }
    }
}
