extern(c, struct x_box) type Box;
unchecked extern(c, x_box_add) fn add(b: ref<write,Box>, v: i32) -> i32;
unchecked extern(c, x_box_get) fn look(b: ref<read,Box>) -> i32;
unchecked extern(c, store) fn c_store(b: ref<write,Box>, v: i32) -> unit;
fn twice(b: ref<write,Box>, v: i32) -> unit {
    add(b, v);
    add(b, v);
}
fn see(b: ref<read,Box>) -> i32 { look(b) }
export(c) fn go(nonnull b: ref<write,Box>, v: i32) -> i32 {
    c_store(b, i32(4));
    twice(b, v);
    return see(b);
}
