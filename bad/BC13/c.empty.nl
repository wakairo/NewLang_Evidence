extern(c, struct x_box) type Box;
unchecked extern(c) fn x_get(b: ref<read,Box>) -> i32;
struct Holder { b: Box, n: i32 }
fn main() -> unit { unit }
