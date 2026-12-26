extern(c, struct x_box) type Box;
extern(c, struct x_box) type Same;
fn look(b: ref<read,Box>) -> i32 { i32(1) }
fn bad(c: ref<read,Same>) -> i32 { look(c) }
fn main() -> unit { unit }
