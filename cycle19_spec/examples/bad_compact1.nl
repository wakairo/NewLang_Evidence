export(c) fn f(nonnull s: span<write,u8>) -> usize { loop (i = usize(0), k = usize(1)) { if (i < len(s)) { store(element(s, k), u8(1)); continue(i + usize(1), k + usize(1)); } else { break k; } } }
