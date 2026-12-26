extern(c, struct x_box) type Box;
unchecked extern(c) fn x_get(b: ref<read,Box>) -> i32;
unchecked extern(c) fn x_all(b: span<read,Box>) -> i32;
fn main() -> unit { unit }
