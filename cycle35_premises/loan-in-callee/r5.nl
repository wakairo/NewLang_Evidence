struct P { a: u32, b: u32 }
fn main() -> unit { let x = P { a: u32(1), b: u32(2) }; let p = loan_read(x) { |r| ptr_from_ref(r@a) }; let v = loan_read_ptr(p) { |r| read(r) }; assert(v == u32(1)); unit }
