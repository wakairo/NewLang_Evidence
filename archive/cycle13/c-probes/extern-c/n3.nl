extern(c) type S;
unchecked extern(c) fn f(a: ref<write,S>, b: ref<write,S>) -> i32;
fn h(a: ref<write,S>, b: ref<write,S>) -> i32 { f(a, b) }
export(c) fn g(nonnull s: ref<write,S>) -> i32 { h(s, s) }
