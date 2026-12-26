unchecked extern(c) fn x_f(v: i64) -> i32;
export(c) fn go(v: i64) -> i32 { x_f(v) }
