fn last_index(s: span<read,u8>, x: u8, missing: usize) -> usize {
    loop (end = len(s)) {
        if (end == usize(0)) {
            return missing;
        } else {
        };
        let at = end - usize(1);
        if (at < len(s)) {
            let c = read(element(s, end));
            if (c == x) {
                return at;
            } else {
                continue(at);
            }
        } else {
            return missing;
        }
    }
}
