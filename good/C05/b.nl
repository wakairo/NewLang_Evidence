unchecked extern(c) fn x_next() -> i32;
unchecked extern(c) fn x_pair(a: i32, b: i32) -> i32;
export(c) fn go() -> i32 {
    let unused = x_next();
    let a = x_next();
    let b = x_next();
    x_pair(a, b)
}
