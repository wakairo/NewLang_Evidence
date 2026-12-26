export(c) fn dup(nonnull a: span<write,usize>) -> bool { if (usize(1) < len(a)) { let k = read(element(a, usize(0))); store(element(a, usize(1)), k); true } else { false } }
