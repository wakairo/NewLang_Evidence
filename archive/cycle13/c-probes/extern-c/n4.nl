extern(c) type S;
unchecked extern(c) fn f(a: ref<write,S>, b: ref<read,S>) -> i32;
export(c) fn g(nonnull s: ref<write,S>, nonnull t: ref<write,S>) -> i32 { f(s, s) }
