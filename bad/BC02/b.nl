unchecked extern(c) fn x_set(v: ref<write,i32>) -> unit;
struct Pair { d: i32, e: i32 }
fn bad(top: i32) -> i32 {
    let p = Pair { d: i32(4), e: i32(4) };
    loan_write(p@d) { |w| x_set(w) };
    let d = p@d;
    top / d
}
fn main() -> unit {
    let r = bad(i32(100));
}
