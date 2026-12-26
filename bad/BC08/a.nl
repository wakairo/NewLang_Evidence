unchecked extern(c) fn x_swap(a: ref<write,i32>, b: ref<write,i32>) -> unit;
unchecked extern(c) fn x_copy(d: span<write,u8>, s: span<read,u8>) -> unit;
fn bad(x: i32) -> i32 {
    let v = x;
    loan_write(v) { |w| x_swap(w, w) };
    v
}
fn main() -> unit {
    let r = bad(i32(1));
}
