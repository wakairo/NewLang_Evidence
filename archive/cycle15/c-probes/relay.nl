extern(c) type Log;
fn in(l: ref<write,Log>) -> u8 { u8(1) }
export(c) fn go(nonnull l: ref<write,Log>) -> u8 { in(l) }
