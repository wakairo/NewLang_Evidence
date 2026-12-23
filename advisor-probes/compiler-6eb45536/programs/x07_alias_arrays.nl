fn g(p: ref<write,Array<u8,5>>, q: ref<write,Array<u8,5>>) -> unit { unit }
fn main() -> unit { let a = Array<u8,5>{u8(5),u8(3),u8(4),u8(1),u8(2)}; loan_write(a) { |r| g(r, r) }; unit }
