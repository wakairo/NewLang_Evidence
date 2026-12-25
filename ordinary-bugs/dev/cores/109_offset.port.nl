fn parse(t: ref<write,i32>) -> bool { store(t, i32(0)); true }
fn dst(std: i32) -> i32 {
    let d = i32(0);
    loan_write(d) { |r| parse(r); unit };
    if (d == i32(0)) { if (std > i32(-100000)) { std - i32(3600) } else { i32(0) } } else { d }
}
fn main() -> unit { unit }
