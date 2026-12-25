export(c) fn blank_core(nonnull filled: ref<write,usize>, nonnull reached: ref<write,usize>, nonnull buf: span<write,u8>, nonnull ch: span<read,u8>, width: usize, next_tab: usize, prev_blank: bool) -> u8 {
    let before = read(reached);
    if (before > usize(9223372036854775807)) { return u8(2); } else { unit };
    if (width > usize(2)) { return u8(2); } else { unit };
    let column = before + width;
    store(reached, column);
    if (prev_blank) { if (column >= next_tab) { return u8(1); } else { unit } } else { unit };
    let used = read(filled);
    if (used > len(buf)) { return u8(3); } else { unit };
    let room = len(buf) - used;
    if (len(ch) > room) { return u8(3); } else { unit };
    let end = used + len(ch);
    let place = subspan(buf, used, len(ch));
    loop (i = usize(0)) {
        if (i < len(ch)) {
            if (i < len(place)) { store(element(place, i), read(element(ch, i))); continue(i + usize(1)); } else { break unit; }
        } else { break unit; }
    };
    store(filled, end);
    u8(0)
}
