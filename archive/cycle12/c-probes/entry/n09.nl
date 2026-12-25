export(c) fn f(nonnull n: span<write,usize>, nonnull m: span<read,usize>, nonnull a: span<read,u8>) -> u8 {
  if (len(n) == usize(1)) { if (len(m) == usize(1)) {
  if (read(element(m, usize(0))) < len(a)) { copy_elements(n, m); store(element(n, usize(0)), usize(99)); read(element(a, read(element(m, usize(0))))) } else { u8(0) } } else { u8(0) } } else { u8(0) } }
