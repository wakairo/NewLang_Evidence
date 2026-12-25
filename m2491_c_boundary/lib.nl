fn find(s: span<read,u8>, x: u8) -> bool {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) { return true; } else { continue(i + usize(1)); }
        } else { return false; }
    }
}
