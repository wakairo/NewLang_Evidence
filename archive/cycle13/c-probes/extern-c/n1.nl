unchecked extern(c) fn f(a: ref<write,u8>, b: ref<write,u8>) -> i32;
export(c) fn g(nonnull s: ref<write,u8>) -> i32 { f(s, s) }
