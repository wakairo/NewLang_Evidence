extern(c, struct x_box) type Box;
unchecked extern(c) fn x_reset(b: ref<write,Box>) -> unit;
fn bad(b: ref<read,Box>) -> unit { x_reset(b) }
fn main() -> unit { unit }
