extern(c, struct x_box) type Box;
unchecked extern(c) fn x_get(b: ref<read,Box>) -> i32;
fn bad(a: ref<write,Box>, b: ref<write,Box>) -> i32 {
    swap(a, b);
    i32(0)
}
fn main() -> unit { unit }
