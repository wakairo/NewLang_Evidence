extern(c, struct x_box) type Box;
unchecked extern(c) fn x_get(b: ref<read,Box>) -> i32;
fn bad(b: ref<read,Box>) -> i32 {
    read(b@v)
}
fn main() -> unit { unit }
