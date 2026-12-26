extern(c) type x_box_t;
unchecked extern(c, x_box_add) fn add(b: ref<write,x_box_t>, v: i32) -> i32;
unchecked extern(c, x_box_get) fn look(b: ref<read,x_box_t>) -> i32;
unchecked extern(c, store) fn c_store(b: ref<write,x_box_t>, v: i32) -> unit;
export(c) fn go(nonnull b: ref<write,x_box_t>, v: i32) -> i32 {
    let scratch = i32(4);
    loan_write(scratch) { |w| store(w, read(w)) };
    c_store(b, scratch);
    add(b, v);
    add(b, v);
    look(b)
}
