export(c) fn f(nonnull n: span<write,usize>, nonnull m: span<read,usize>, nonnull a: span<read,u8>) -> u8 {
  if (len(n) == len(m)) { if (usize(1) < len(n)) {
  if (read(element(m, usize(1))) < len(a)) { copy_elements(n, m); read(element(a, read(element(m, usize(1))))) } else { u8(0) } } else { u8(0) } } else { u8(0) } }
