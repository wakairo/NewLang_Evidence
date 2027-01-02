fn pass(p: ptr<u32>) -> ptr<u32> { p }
fn main() -> unit { let x = u32(7); let p = loan_read(x) { |r| ptr_from_ref(r) }; let q = pass(p); let v = loan_read_ptr(q) { |r| read(r) }; assert(v == u32(7)); unit }
