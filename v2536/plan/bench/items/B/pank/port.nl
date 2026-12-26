// Copies what fits and returns the number of bytes.
export(c) fn more(nonnull to: span<write,u8>, nonnull post: span<read,u8>, speed: i64) -> usize {
    let n = if (len(post) <= len(to)) { len(post) } else { len(to) };
    copy_elements(subspan(to, usize(0), n), subspan(post, usize(0), n));
    n
}
