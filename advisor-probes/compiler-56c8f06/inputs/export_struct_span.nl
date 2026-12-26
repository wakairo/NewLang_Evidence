struct Hdr { name: usize, name_len: usize, value: usize, value_len: usize }
export(c) fn f(nonnull h: span<write,Hdr>) -> usize { len(h) }
