export(c) fn count_byte(nonnull s: span<read,u8>, x: u8) -> usize {
    loop (i = usize(0), n = usize(0)) {
        if (i >= len(s)) { break n; } else { unit };
        let hit = read(element(s, i)) == x;
        continue(i + usize(1), if (hit) { n + usize(1) } else { n });
    }
}
