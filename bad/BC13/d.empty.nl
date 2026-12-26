extern(c, struct x_box) type Box;
unchecked extern(c) fn x_get(b: ref<read,Box>) -> i32;
fn bad(b: Option<Box>) -> i32 { i32(0) }
fn main() -> unit { unit }
