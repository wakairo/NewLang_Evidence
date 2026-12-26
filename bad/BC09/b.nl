unchecked extern(c) fn x_set(v: ref<write,i32>) -> unit;
fn bad(v: i32) -> unit {
    let d = v;
    loan_read(d) { |r| x_set(r) }
}
fn main() -> unit {
    let r = bad(i32(1));
}
