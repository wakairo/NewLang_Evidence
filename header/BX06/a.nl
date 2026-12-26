unchecked extern(c) fn x_f(v: i64) -> unit;
export(c) fn go(v: i64) -> unit { x_f(v) }
