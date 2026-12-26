export(c) fn copy_dictionary(nonnull window: span<read,u8>, nonnull to: span<write,u8>, next: usize) -> bool {
    let have = len(to);
    if (have > len(window)) { return false; } else { unit };
    if (next > have) { return false; } else { unit };
    let tail = have - next;
    copy_elements(subspan(to, usize(0), tail), subspan(window, next, tail));
    copy_elements(subspan(to, have, next), subspan(window, usize(0), next));
    true
}
