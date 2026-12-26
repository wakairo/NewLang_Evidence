extern(c) type S;
unchecked extern(c) fn g(s: ref<read,S>) -> i32;
unchecked extern(c) fn b() -> bool;
export(c) fn f(nonnull s: ref<read,S>) -> i32 { loop (i = i32(0)) { if (i == i32(3)) { break i; } else { continue(g(s)); } } }
