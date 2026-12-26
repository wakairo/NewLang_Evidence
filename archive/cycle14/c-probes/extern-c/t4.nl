extern(c) type S;
unchecked extern(c) fn g(s: ref<read,S>) -> i32;
unchecked extern(c) fn b() -> bool;
sum T { A(ref<read,S>), B } export(c) fn f() -> i32 { i32(0) }
