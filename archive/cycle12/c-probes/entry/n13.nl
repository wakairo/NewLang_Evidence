export(c) fn f(nonnull n: span<write,usize>, nonnull m: span<read,usize>, nonnull a: span<read,u8>) -> u8 {
  if (len(n) == len(m)) { if (usize(0) < len(n)) {
  if (read(element(n, usize(0))) < len(a)) { copy_elements(n, m); read(element(a, read(element(n, usize(0))))) } else { u8(0) } } else { u8(0) } } else { u8(0) } }
