// Copies what fits and what the speed allows, and returns the number of bytes.
export(c) fn more(nonnull to: span<write,u8>, nonnull post: span<read,u8>, speed: i64) -> usize {
    let left = len(post);
    assert(left <= usize(4611686018427387903));
    if (speed > i64(0)) {
        let s = usize(speed);
        if (s < left && s < len(to)) {
            copy_elements(subspan(to, usize(0), s), subspan(post, usize(0), s));
            return s;
        } else { unit }
    } else { unit };
    let n = if (left <= len(to)) { left } else { len(to) };
    copy_elements(subspan(to, usize(0), n), subspan(post, usize(0), n));
    n
}
