extern(c, struct x_box) type Box;
unchecked extern(c) fn x_into(a: ref<write,Box>, b: ref<read,Box>) -> i32;
fn bad(b: ref<write,Box>) -> i32 {
    x_into(b, b)
}
fn main() -> unit { unit }
