unchecked extern(c) fn x_next() -> i32;
unchecked extern(c) fn x_pair(a: i32, b: i32) -> i32;
fn tick() -> i32 { x_next() }
export(c) fn go() -> i32 {
    tick();
    let a = tick();
    return x_pair(a, tick());
}
