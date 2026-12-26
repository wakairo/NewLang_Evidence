extern(c, x_box_t) type Box;
unchecked extern(c, x_box_add) fn add(b: ref<write,Box>, v: i32) -> i32;
unchecked extern(c, x_box_get) fn look(b: ref<read,Box>) -> i32;
unchecked extern(c, store) fn c_store(b: ref<write,Box>, v: i32) -> unit;
unchecked extern(c, x_box_add) fn plus(target: ref<write,Box>, amount: i32) -> i32;
export(c) fn go(nonnull b: ref<write,Box>, v: i32) -> i32 {
    c_store(b, i32(4));
    let p = add(b, v);
    let q = plus(b, v);
    let r = look(b);
    r
}
