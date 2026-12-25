export(c) fn f(nonnull a: span<write,u8>, nonnull b: span<read,u8>) -> u8 {
  if (len(a) == usize(4)) { if (len(b) == usize(4)) { let x = read(element(b, usize(0)));
    if (x < u8(4)) { copy_elements(a, b); read(element(a, usize_from(read(element(b, usize(0)))))) } else { u8(0) } } else { u8(0) } } else { u8(0) } }
