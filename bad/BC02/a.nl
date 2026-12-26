unchecked extern(c) fn x_set(v: ref<write,i32>) -> unit;
fn bad(top: i32) -> i32 {
    let d = i32(4);
    loan_write(d) { |w| x_set(w) };
    top / d
}
fn main() -> unit {
    let r = bad(i32(100));
}
