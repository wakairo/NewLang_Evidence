fn min(a: usize, b: usize) -> usize { if (a < b) { a } else { b } }
export(c) fn more(nonnull to: span<write,u8>, nonnull post: span<read,u8>, speed: i64) -> usize {
    let m = min(len(post), len(to));
    let n = if (speed > i64(0)) { min(usize(speed), m) } else { m };
    copy_elements(subspan(to, usize(0), n), subspan(post, usize(0), n));
    n
}
