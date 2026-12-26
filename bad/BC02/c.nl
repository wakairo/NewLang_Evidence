unchecked extern(c) fn x_set4(v: ref<write,Array<i32,4>>) -> unit;
fn bad(top: i32) -> i32 {
    let a = Array<i32,4>{i32(4), i32(4), i32(4), i32(4)};
    loan_write(a) { |w| x_set4(w) };
    let d = loan_read(a) { |r| read(element(array_span(r), usize(2))) };
    top / d
}
fn main() -> unit {
    let r = bad(i32(100));
}
