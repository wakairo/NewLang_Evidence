extern(c) type Log;
unchecked extern(c) fn lf(l: ref<write,Log>) -> i32;
export(c) fn go(nonnull l: ref<write,Log>) -> i32 { i32(1) }
