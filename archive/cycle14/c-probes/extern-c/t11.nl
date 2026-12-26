extern(c) type S;
unchecked extern(c) fn g(s: ref<read,S>) -> i32;
unchecked extern(c) fn b() -> bool;
fn h<T>(x: ref<read,T>) -> i32 { i32(0) } export(c) fn f(nonnull s: ref<read,S>) -> i32 { h<S>(s) }
