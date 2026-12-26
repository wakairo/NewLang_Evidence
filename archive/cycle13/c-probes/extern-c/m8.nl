extern(c) type S;
unchecked extern(c) fn f(a: ref<read,S>) -> i32;
export(c) fn g(nonnull s: ref<read,S>) -> i32 { let a = f(s); f(s) + a - a }
