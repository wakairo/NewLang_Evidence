export(c) fn f(nonnull s: span<read,u8>, w: usize, y: usize) -> usize { if (w == usize(0)) { return usize(0); } else { }; if (y < len(s) / w) { len(subspan(s, y * w, w)) } else { usize(0) } }
