unchecked extern(c) fn x_f(v: ref<read,i32>) -> i32;
export(c) fn go(nonnull v: ref<read,i32>) -> i32 { x_f(v) }
