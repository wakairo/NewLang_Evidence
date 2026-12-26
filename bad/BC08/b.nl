unchecked extern(c) fn x_swap(a: ref<write,i32>, b: ref<write,i32>) -> unit;
unchecked extern(c) fn x_copy(d: span<write,u8>, s: span<read,u8>) -> unit;
fn bad(s: span<write,u8>) -> unit {
    x_copy(s, s)
}
fn main() -> unit {
    let a = Array<u8,3>{u8(1), u8(2), u8(3)};
    let r = loan_write(a) { |w| bad(array_span(w)) };
}
