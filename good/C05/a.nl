unchecked extern(c) fn x_next() -> i32;
unchecked extern(c) fn x_pair(a: i32, b: i32) -> i32;
export(c) fn go() -> i32 {
    x_next();
    x_pair(x_next(), x_next())
}
