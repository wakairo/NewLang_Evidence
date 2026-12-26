extern(c, struct x_box) type Box;
unchecked extern(c) fn x_get(b: ref<read,Box>) -> i32;
fn bad(b: ref<read,Box>) -> i32 {
    let p = ptr_from_ref(b);
    i32(0)
}
fn main() -> unit { unit }
