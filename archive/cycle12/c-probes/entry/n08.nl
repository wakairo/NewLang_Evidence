export(c) fn f(nonnull n: ref<write,usize>, nonnull a: span<read,u8>) -> u8 {
  if (read(n) < len(a)) { store(n, usize(9)); read(element(a, read(n))) } else { u8(0) } }
