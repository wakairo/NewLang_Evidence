unchecked extern(c) fn x_swap(a: ref<write,i32>, b: ref<write,i32>) -> unit;
unchecked extern(c) fn x_copy(d: span<write,u8>, s: span<read,u8>) -> unit;
fn bad(s: span<write,u8>) -> unit {
    x_copy(s, s)
}
fn main() -> unit { unit }
