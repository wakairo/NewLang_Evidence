// Does a name fit a pattern with * and ?
fn fits(pattern: span<read,u8>, name: span<read,u8>) -> bool {
    if (len(pattern) == usize(0)) { return len(name) == usize(0); } else { unit };
    let p = read(element(pattern, usize(0)));
    let pattern_rest = subspan(pattern, usize(1), len(pattern) - usize(1));
    if (p == u8(42)) {
        if (fits(pattern_rest, name)) { return true; } else { unit };
        if (len(name) == usize(0)) { return false; } else { unit };
        return fits(pattern, subspan(name, usize(1), len(name) - usize(1)));
    } else { unit };
    if (len(name) == usize(0)) { return false; } else { unit };
    if (p != u8(63) && p != read(element(name, usize(0)))) { return false; } else { unit };
    fits(pattern_rest, subspan(name, usize(1), len(name) - usize(1)))
}
export(c) fn glob(nonnull pattern: span<read,u8>, nonnull name: span<read,u8>) -> bool { fits(pattern, name) }
