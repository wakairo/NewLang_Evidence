extern(c) type S;
unchecked extern(c) fn g(s: ref<read,S>) -> i32;
unchecked extern(c) fn b() -> bool;
export(c) fn f(nonnull s: ref<read,S>) -> i32 { let q = Option<ref<read,S>>::Some(s); i32(0) }
