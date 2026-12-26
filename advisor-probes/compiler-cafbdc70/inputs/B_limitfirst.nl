export(c) fn more(nonnull to: span<write,u8>, nonnull post: span<read,u8>, speed: i64) -> usize {
    let cap = if (speed > i64(0)) { usize(speed) } else { len(to) };
    let a = if (cap <= len(to)) { cap } else { len(to) };
    let n = if (a <= len(post)) { a } else { len(post) };
    copy_elements(subspan(to, usize(0), n), subspan(post, usize(0), n));
    n
}
