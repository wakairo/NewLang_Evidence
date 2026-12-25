fn same_text(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) == len(b)) { } else { return false; };
    loop (i = len(a)) {
        if (i > usize(0)) {
            let at = i - usize(1);
            if (read(element(a, at)) == read(element(b, at))) { continue(at); } else { return false; }
        } else { return true; }
    }
}
