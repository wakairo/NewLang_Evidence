export(c) fn more(nonnull to: span<write,u8>, nonnull post: span<read,u8>, speed: i64) -> usize {
    let m = if (len(post) <= len(to)) { len(post) } else { len(to) };
    let n = if (speed > i64(0) && usize(speed) < m) { usize(speed) } else { m };
    copy_elements(subspan(to, usize(0), n), subspan(post, usize(0), n));
    n
}
