struct T { x: u32 }
struct S { t: T, n: u8 }
fn main() -> unit { let t = T { x: u32(1) }; let r = loan_read(t) { |w| read(w@x) }; assert(r == u32(1)) }
