fn f(a: ref<write,u8>, b: ref<write,u8>) -> i32 { store(a, u8(1)); store(b, u8(2)); i32(0) }
export(c) fn g(nonnull s: ref<write,u8>) -> i32 { f(s, s) }
