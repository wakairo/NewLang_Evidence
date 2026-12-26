export(c) fn more(nonnull to: span<write,u8>, nonnull post: span<read,u8>, speed: usize) -> usize {
    let m = if (len(post) <= len(to)) { len(post) } else { len(to) };
    let n = if (speed != usize(0) && speed < m) { speed } else { m };
    copy_elements(subspan(to, usize(0), n), subspan(post, usize(0), n));
    n
}
