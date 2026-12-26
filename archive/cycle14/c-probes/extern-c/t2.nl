extern(c) type S;
unchecked extern(c) fn g(s: ref<read,S>) -> i32;
unchecked extern(c) fn b() -> bool;
export(c) fn f() -> i32 { match try_allocate_one<S>() { None => { i32(0) }, Some(o) => { i32(1) }, } }
