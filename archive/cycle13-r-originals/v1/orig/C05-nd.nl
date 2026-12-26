fn find_gap(s: span<read,bool>) -> usize {
    let n = len(s);
    let at = loop (i = usize(0)) {
        if (i < n) {
            if (read(element(s, i))) {
                continue(i + usize(1));
            } else {
                break i;
            }
        } else {
            break false;
        }
    };
    if (at < n) {
        at
    } else {
        usize(99)
    }
}
