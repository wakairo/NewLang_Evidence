unchecked extern(c, go) fn again(v: i32) -> i32;
export(c) fn go(v: i32) -> i32 { again(v) }
fn main() -> unit { unit }
