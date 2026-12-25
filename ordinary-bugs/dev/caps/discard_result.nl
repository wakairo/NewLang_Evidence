fn parse(t: ref<write,i32>) -> bool { false }
fn main() -> unit { let d = i32(0); loan_write(d) { |r| parse(r); unit }; unit }
