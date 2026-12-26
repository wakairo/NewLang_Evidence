extern(c, struct x_box) type Box;
unchecked extern(c) fn x_same(a: ref<read,Box>, b: ref<read,Box>) -> i32;
unchecked extern(c) fn x_into(a: ref<write,Box>, b: ref<read,Box>) -> i32;
fn m1(a: ref<read,Box>, b: ref<read,Box>) -> i32 { x_same(a, b) }
fn m2(a: ref<write,Box>, b: ref<read,Box>) -> i32 {
    let r = x_into(a, b);
    return r;
}
export(c) fn same(nonnull a: ref<read,Box>, nonnull b: ref<read,Box>) -> i32 { m1(a, b) }
export(c) fn into(nonnull a: ref<write,Box>, nonnull b: ref<read,Box>) -> i32 { m2(a, b) }
