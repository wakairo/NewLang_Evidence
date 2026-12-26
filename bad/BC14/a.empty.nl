extern(c, struct x_box) type Box;
extern(c, struct x_cup) type Cup;
unchecked extern(c) fn x_get(b: ref<read,Box>) -> i32;
fn bad(c: ref<read,Cup>) -> i32 { x_get(c) }
fn main() -> unit { unit }
